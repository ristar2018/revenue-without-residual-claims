# -*- coding: utf-8 -*-
"""
阶段 1：事件级金额分解（RQ2 主贡献证据链）

口径（写死）：
  1. 事件 = 相邻年度对 (code, year-1) -> (code, year)，要求 year - year_l == 1。
  2. 背离事件（divergence）：d_revenue > 0 且 d_np_parent < 0（归母净利润金额变化，不用利润率）。
     对照事件（aligned_growth）：d_revenue > 0 且 d_np_parent >= 0。
  3. 金额恒等式（逐事件闭合，容差 1e-6 元）：
        d_np_parent = d_adj - d_minority - d_interest - d_impair - d_da
     其中（金额 = 对应利润率 × 当年营业收入，来自 rq2_decomp.csv）
        np_parent_amt = net_margin * revenue
        adj_amt       = adj_margin * revenue
        minority_amt  = minority * revenue
        interest_amt  = int_burden * revenue
        impair_amt    = impair * revenue
        da_amt        = da_int * revenue
  4. 匹配：两年均 complete==True 才进入事件样本。
        matched_A2      = 两年 tier 均为 A 且两年 complete
        matched_alltier = 两年 complete 但非全 A
        unmatched       = 任一年 complete==False（原因取该年 flag）
  5. 输出：
        data/divergence_event_match.csv    全部相邻年度对 + 事件类型 + 匹配状态
        data/event_accounting_bridge.csv   匹配事件的金额级分解
        data/event_match_coverage.csv      匹配覆盖与未匹配原因
        data/event_accounting_summary.csv  背离 vs 其他收入增长事件的分支均值/中位数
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

    # 事件类型
    def etype(r):
        if not np.isfinite(r["d_revenue"]) or r["d_revenue"] <= 0:
            return "revenue_decline_or_flat"
        return "divergence" if r["d_np_parent"] < 0 else "aligned_growth"
    m["event_type"] = m.apply(etype, axis=1)
    m["rev_growth"] = m["d_revenue"] > 0
    m["divergence"] = m["event_type"] == "divergence"

    # 匹配状态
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
    # 闭合检查（所有相邻对都必须闭合，不只匹配样本）
    mx = float((m["residual"].abs() / m["revenue"]).max())
    if mx > 1e-9:
        raise SystemExit("金额恒等式不闭合：max|resid|/revenue=%.3e" % mx)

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

    # 覆盖与未匹配原因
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

    # 未匹配原因明细
    um = m[m["match_status"] == "unmatched_incomplete"].copy()
    rc = (um.groupby(["event_type", "match_reason"]).size().reset_index(name="n")
            .sort_values("n", ascending=False))
    rc.to_csv(D("data", "event_unmatched_reasons.csv"), index=False, encoding="utf-8-sig")

    # 分支汇总：背离 vs 其他收入增长
    rows = []
    for et in ["divergence", "aligned_growth"]:
        x = s[s["event_type"] == et]
        for stat in ["mean", "median"]:
            r = dict(event_type=et, stat=stat, n=len(x))
            for c in ["d_revenue", "d_np_parent", "d_adj", "d_minority", "d_interest", "d_impair", "d_da"]:
                r[c] = getattr(x[c], stat)() / 1e8  # 亿元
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
    print("\n== summary (亿元 / 占上年营收%) ==")
    print(sm.round(2).to_string(index=False))
    print("\nmax|resid|=%.3e" % mx)


if __name__ == "__main__":
    main()
