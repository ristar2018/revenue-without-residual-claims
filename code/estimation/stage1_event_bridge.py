# -*- coding: utf-8 -*-
"""
Stage 1: event-level decomposition in monetary amounts (the main RQ2 evidence chain)

Definitions (fixed):
  1. Event = adjacent year pair (code, year-1) -> (code, year) with year - year_l == 1.
  2. Divergence event: d_revenue > 0 and d_np_parent < 0 (change in net profit attributable to parent, in amounts, not in margins).
     Control event (aligned_growth): d_revenue > 0 and d_np_parent >= 0.
  3. Amount identity (closed for every event, tolerance 1e-6 yuan):
        d_np_parent = d_adj - d_minority - d_interest - d_impair - d_da
     where (amount = the corresponding margin x revenue of that year, from rq2_decomp.csv)
        np_parent_amt = net_margin * revenue
        adj_amt       = adj_margin * revenue
        minority_amt  = minority * revenue
        interest_amt  = int_burden * revenue
        impair_amt    = impair * revenue
        da_amt        = da_int * revenue
  4. Matching: both years must have complete==True to enter the event sample.
        matched_A2      = both years tier A and both complete
        matched_alltier = both years complete but not all-A
        unmatched       = either year complete==False (reason taken from that year's flag)
  5. Output:
        data/divergence_event_match.csv    all adjacent year pairs + event type + match status
        data/event_accounting_bridge.csv   amount-level decomposition of the matched events
        data/event_match_coverage.csv      matching coverage and reasons for non-matching
        data/event_accounting_summary.csv  branch means / medians, divergence vs other revenue-growth events
"""
import os
import pandas as pd
import numpy as np

def _data_root(start):
    p = os.path.abspath(start)
    while True:
        if os.path.isdir(os.path.join(p, "data")):
            return p
        parent = os.path.dirname(p)
        if parent == p:
            raise SystemExit("data/ directory not found above %s" % start)
        p = parent


ROOT = _data_root(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)

MARGIN_COLS = ["net_margin", "adj_margin", "minority", "int_burden", "impair", "da_int"]
AMT_COLS = ["np_parent_amt", "adj_amt", "minority_amt", "interest_amt", "impair_amt", "da_amt"]


def build():
    d = pd.read_csv(D("data", "rq2_decomp.csv"), dtype={"code": str}).sort_values(["code", "year"])
    for c, a in zip(MARGIN_COLS, AMT_COLS):
        d[a] = d[c] * d["revenue"]
    d["complete"] = d["complete"].astype(bool)

    lagcols = ["year", "revenue"] + AMT_COLS + ["net_margin", "complete", "tier", "flag"]
    L = d[["code"] + lagcols].copy()
    L.columns = ["code"] + [c + "_l" for c in lagcols]
    m = d.merge(L, on="code", how="left")
    m = m[m["year"] - m["year_l"] == 1].copy()

    m["d_revenue"] = m["revenue"] - m["revenue_l"]
    m["d_np_parent"] = m["np_parent_amt"] - m["np_parent_amt_l"]
    m["d_adj"] = m["adj_amt"] - m["adj_amt_l"]
    m["d_minority"] = m["minority_amt"] - m["minority_amt_l"]
    m["d_interest"] = m["interest_amt"] - m["interest_amt_l"]
    m["d_impair"] = m["impair_amt"] - m["impair_amt_l"]
    m["d_da"] = m["da_amt"] - m["da_amt_l"]
    m["d_net_margin"] = m["net_margin"] - m["net_margin_l"]
    m["residual"] = m["d_np_parent"] - (m["d_adj"] - m["d_minority"] - m["d_interest"]
                                        - m["d_impair"] - m["d_da"])

    # event type
    def etype(r):
        if not np.isfinite(r["d_revenue"]) or r["d_revenue"] <= 0:
            return "revenue_decline_or_flat"
        return "divergence" if r["d_np_parent"] < 0 else "aligned_growth"
    m["event_type"] = m.apply(etype, axis=1)
    m["rev_growth"] = m["d_revenue"] > 0
    m["divergence"] = m["event_type"] == "divergence"

    # match status
    def mstat(r):
        if r["event_type"] == "revenue_decline_or_flat":
            return "not_applicable"
        both = bool(r["complete"]) and bool(r["complete_l"])
        if both:
            return "matched_A2" if (r["tier"] == "A" and r["tier_l"] == "A") else "matched_alltier"
        return "unmatched_incomplete"
    m["match_status"] = m.apply(mstat, axis=1)

    def mreason(r):
        if r["match_status"] != "unmatched_incomplete":
            return ""
        bad = []
        if not bool(r["complete"]):
            bad.append("t:" + str(r["flag"]))
        if not bool(r["complete_l"]):
            bad.append("t-1:" + str(r["flag_l"]))
        return " | ".join(bad)
    m["match_reason"] = m.apply(mreason, axis=1)

    m = m.sort_values(["code", "year"]).reset_index(drop=True)
    return m


def main():
    m = build()
    # closure check (every adjacent pair must close, not only the matched sample)
    mx = float((m["residual"].abs() / m["revenue"]).max())
    if mx > 1e-9:
        raise SystemExit("amount identity does not close: max|resid|/revenue=%.3e" % mx)

    keep = ["code", "year", "tier", "tier_l", "revenue", "revenue_l", "d_revenue",
            "np_parent_amt", "np_parent_amt_l", "d_np_parent", "net_margin", "net_margin_l",
            "d_net_margin", "rev_growth", "divergence", "event_type",
            "complete", "complete_l", "flag", "flag_l", "match_status", "match_reason"]
    m[keep].to_csv(D("data", "divergence_event_match.csv"), index=False, encoding="utf-8-sig")

    s = m[m["match_status"].isin(["matched_A2", "matched_alltier"])].copy()
    s["d_rev_pct"] = s["d_revenue"] / s["revenue_l"] * 100
    s["d_np_pct"] = s["d_np_parent"] / s["revenue_l"] * 100
    for c in ["d_adj", "d_minority", "d_interest", "d_impair", "d_da"]:
        s[c + "_pct_lrev"] = s[c] / s["revenue_l"] * 100
    out = ["code", "year", "tier", "event_type", "match_status", "revenue", "revenue_l",
           "d_revenue", "d_rev_pct", "d_np_parent", "d_np_pct", "d_adj", "d_minority",
           "d_interest", "d_impair", "d_da", "residual"] + \
          [c + "_pct_lrev" for c in ["d_adj", "d_minority", "d_interest", "d_impair", "d_da"]]
    s[out].to_csv(D("data", "event_accounting_bridge.csv"), index=False, encoding="utf-8-sig")

    # coverage and reasons for non-matching
    cov = []
    cov.append(dict(step="S0_consecutive_pairs", n=len(m), note="相邻年度对（year-year_l==1）"))
    cov.append(dict(step="S1_revenue_growth", n=int(m["rev_growth"].sum()), note="d_revenue>0"))
    cov.append(dict(step="S2_divergence", n=int(m["divergence"].sum()), note="d_revenue>0 且 d_np_parent<0"))
    cov.append(dict(step="S3_aligned_growth", n=int((m["event_type"] == "aligned_growth").sum()), note="d_revenue>0 且 d_np_parent>=0"))
    cov.append(dict(step="S4_matched_divergence", n=int((s["event_type"] == "divergence").sum()), note="两年 complete"))
    cov.append(dict(step="S5_matched_aligned", n=int((s["event_type"] == "aligned_growth").sum()), note="两年 complete"))
    cov.append(dict(step="S6_matched_A2_divergence", n=int(((s["event_type"] == "divergence") & (s["match_status"] == "matched_A2")).sum()), note="两年 tier A 且 complete"))
    cov.append(dict(step="S7_matched_A2_aligned", n=int(((s["event_type"] == "aligned_growth") & (s["match_status"] == "matched_A2")).sum()), note="两年 tier A 且 complete"))
    pd.DataFrame(cov).to_csv(D("data", "event_match_coverage.csv"), index=False, encoding="utf-8-sig")

    # detail of the non-matching reasons
    um = m[m["match_status"] == "unmatched_incomplete"].copy()
    rc = (um.groupby(["event_type", "match_reason"]).size().reset_index(name="n")
            .sort_values("n", ascending=False))
    rc.to_csv(D("data", "event_unmatched_reasons.csv"), index=False, encoding="utf-8-sig")

    # branch summary: divergence vs other revenue-growth events
    rows = []
    for et in ["divergence", "aligned_growth"]:
        x = s[s["event_type"] == et]
        for stat in ["mean", "median"]:
            r = dict(event_type=et, stat=stat, n=len(x))
            for c in ["d_revenue", "d_np_parent", "d_adj", "d_minority", "d_interest", "d_impair", "d_da"]:
                r[c] = getattr(x[c], stat)() / 1e8  # RMB 100 million
            for c in ["d_adj_pct_lrev", "d_minority_pct_lrev", "d_interest_pct_lrev",
                      "d_impair_pct_lrev", "d_da_pct_lrev"]:
                r[c] = getattr(x[c], stat)()
            rows.append(r)
    sm = pd.DataFrame(rows)
    sm.to_csv(D("data", "event_accounting_summary.csv"), index=False, encoding="utf-8-sig")

    print("== coverage ==")
    print(pd.DataFrame(cov).to_string(index=False))
    print("\n== unmatched reasons (top) ==")
    print(rc.head(12).to_string(index=False))
    print("\n== summary (RMB 100 million / % of prior-year revenue) ==")
    print(sm.round(2).to_string(index=False))
    print("\nmax|resid|=%.3e" % mx)


if __name__ == "__main__":
    main()
