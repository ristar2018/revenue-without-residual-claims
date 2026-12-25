# -*- coding: utf-8 -*-
"""Stage 2 supplements (2026-12-21): RQ1 period and source sensitivity, test of the coefficient
deviating from -1, audit of the regression construction, adjudication of the 603099/2022 fallback row, Appendix A six-column material.

Reads frozen data only; overwrites no existing output. Outputs:
  data/stage2_rq1_sensitivity.csv
  data/stage2_coef_vs_minus1.csv
  data/stage2_construction_audit.csv
  data/stage2_excl_603099.csv
  data/stage2_appendix_a.csv
  audit/stage2_report.txt
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h2_robust as R  # noqa: E402
import h2_op_layer as OP  # noqa: E402

def _data_root(start):
    for q in [start] + list(start.parents):
        if (q / "data").is_dir():
            return q
    raise SystemExit("data/ directory not found above %s" % start)


ROOT = _data_root(Path(__file__).resolve().parent)
DATA = ROOT / "data"
AUD = ROOT / "audit"
WINSOR, REPS, SEED = 5.0, 999, 20261112
MAIN = ["da_int", "int_burden", "impair"]
LOG: list[str] = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def quad(drev, dnp):
    return ((drev > 0).map({True: "up", False: "dn"}) + "_"
            + (dnp > 0).map({True: "up", False: "dn"}))


# ---------------------------------------------------------------- A. RQ1 sensitivity
def rq1_sensitivity():
    say("\n==== A. RQ1 period and source sensitivity ====")
    pan = pd.read_csv(DATA / "panel_annual_2015_2025_v2.csv", dtype={"code": str}).sort_values(["code", "year"])
    pan["rg"] = pan.groupby("code")["revenue"].pct_change(fill_method=None) * 100
    pan["gnp"] = pan.groupby("code")["net_profit"].pct_change(fill_method=None) * 100
    pan["prev_rev"] = pan.groupby("code")["revenue"].shift(1)
    ok = pan.dropna(subset=["rg", "gnp", "prev_rev"])
    ok = ok[ok.prev_rev > 0].copy()
    ok["q_growth"] = quad(ok.rg, ok.gnp)
    rows = []
    for scope in ("all", "A", "B", "C"):
        s = ok if scope == "all" else ok[ok.tier == scope]
        for tag, ss in (("2015-2025", s), ("excl_2025", s[s.year != 2025])):
            c = ss.q_growth.value_counts()
            n = len(ss)
            div = int(c.get("up_dn", 0))
            rows.append(dict(scope=scope, window=tag, n=n, firms=ss.code.nunique(), up_dn=div,
                             rate_pct=round(100.0 * div / n, 1)))
            say(f"  [growth|{scope:3s}|{tag:10s}] n={n:3d} firms={ss.code.nunique():2d} up_dn={div:3d} "
                f"({100.0 * div / n:.1f}%)")
    # source sensitivity: recompute the same 2x2 on the hand-extracted PDF track (fin_panel_clean) revenue / net_profit
    fin = pd.read_csv(DATA / "fin_panel_clean.csv", dtype={"code": str})
    tier = pan[["code", "tier"]].drop_duplicates()
    fin = fin.merge(tier, on="code", how="left").sort_values(["code", "year"])
    fin["rg_pdf"] = fin.groupby("code")["revenue"].pct_change(fill_method=None) * 100
    fin["gnp_pdf"] = fin.groupby("code")["net_profit"].pct_change(fill_method=None) * 100
    fin["prev_rev_pdf"] = fin.groupby("code")["revenue"].shift(1)
    fok = fin.dropna(subset=["rg_pdf", "gnp_pdf", "prev_rev_pdf"])
    fok = fok[fok.prev_rev_pdf > 0].copy()
    fok["q_growth_pdf"] = quad(fok.rg_pdf, fok.gnp_pdf)
    for scope in ("all", "A"):
        s = fok if scope == "all" else fok[fok.tier == scope]
        c = s.q_growth_pdf.value_counts()
        n = len(s)
        div = int(c.get("up_dn", 0))
        rows.append(dict(scope=scope, window="pdf_source", n=n, firms=s.code.nunique(), up_dn=div,
                         rate_pct=round(100.0 * div / n, 1)))
        say(f"  [growth|{scope:3s}|pdf_source] n={n:3d} firms={s.code.nunique():2d} up_dn={div:3d} "
            f"({100.0 * div / n:.1f}%)")
    # paired comparison on the same observation pairs (EM track vs PDF track)
    mm = ok.merge(fok[["code", "year", "q_growth_pdf"]], on=["code", "year"], how="inner")
    for scope in ("all", "A"):
        s = mm if scope == "all" else mm[mm.tier == scope]
        same = int((s.q_growth == s.q_growth_pdf).sum())
        e = int((s.q_growth == "up_dn").sum())
        p = int((s.q_growth_pdf == "up_dn").sum())
        say(f"  [paired|{scope:3s}] n={len(s)} agree={same} ({100.0 * same / len(s):.1f}%) "
            f"EM divergence={e} PDF divergence={p} reclassified={len(s) - same}")
        rows.append(dict(scope=scope, window="paired_agree", n=len(s), firms=s.code.nunique(),
                         up_dn=e, rate_pct=round(100.0 * same / len(s), 1)))
    pd.DataFrame(rows).to_csv(DATA / "stage2_rq1_sensitivity.csv", index=False, encoding="utf-8-sig")


# ------------------------------------------------------------ B/C/D regression checks
def reg_checks():
    df, gap0, clipped = OP.load()
    say("\n==== C. Audit of the regression construction ====")
    say(f"  sample n={len(df)} firms={df['code'].nunique()}  tiers={df.tier.unique().tolist()}")
    say(f"  max identity residual before winsorising = {gap0:.3e}")
    say(f"  clipped observations per variable = {clipped}")
    # identity residual after winsorising
    resid_w = (df.adj_margin - df.minority - df.int_burden - df.impair - df.da_int - df.net_margin).abs()
    say(f"  identity residual after winsorising: max={resid_w.max():.4f} mean={resid_w.mean():.5f} "
        f"obs with |resid|>1e-6 = {int((resid_w > 1e-6).sum())}/{len(df)}")
    say(f"  90th percentile of the residual after winsorising = {resid_w.quantile(.9):.4f}")
    rows = [dict(item="identity_gap_unwinsorised_max", value=float(gap0)),
            dict(item="identity_gap_winsorised_max", value=float(resid_w.max())),
            dict(item="identity_gap_winsorised_mean", value=float(resid_w.mean())),
            dict(item="n_obs_winsorised_gap_gt_1e-6", value=float((resid_w > 1e-6).sum())),
            dict(item="n", value=float(len(df))),
            dict(item="n_firms", value=float(df["code"].nunique()))]
    for c, k in clipped.items():
        rows.append(dict(item=f"clipped_{c}", value=float(k)))

    # basis of adj_margin: is it add-back from consolidated net profit (including minority interests)?
    rq = pd.read_csv(DATA / "rq2_decomp.csv", dtype={"code": str, "year": int})
    fin = pd.read_csv(DATA / "fin_panel_clean.csv", dtype={"code": str, "year": int})
    m = df.merge(fin, on=["code", "year"], how="left", suffixes=("", "_fin"))
    da_cols = [c for c in ["dep_fa", "am_ia", "am_lt"] if c in m.columns]
    m["da_amt"] = m[da_cols].sum(axis=1, skipna=True)
    m["int_amt"] = m["int_exp"].abs()
    # both impairment lines count as 0 when not disclosed: an absent line is a zero balance, not an imputation of missing input (docs/MISSING_DATA.md).
    # missing credit_imp mostly means the line did not exist before 2019 (T1); missing asset_imp mostly means zero (T2);
    # the impair column of rq2_decomp.csv / h2_panel.csv follows the same rule and is checked by checks/verify_numbers_v2.py.
    m["imp_amt"] = m["asset_imp"].abs().fillna(0) + m["credit_imp"].abs().fillna(0)
    m["adj_check"] = (m.net_profit + m.int_amt + m.imp_amt + m.da_amt) / m.revenue_fin
    m["adj_check_npp"] = (m.np_parent + m.int_amt + m.imp_amt + m.da_amt) / m.revenue_fin
    d1 = (m.adj_check - m.adj_margin).abs()
    d2 = (m.adj_check_npp - m.adj_margin).abs()
    say(f"  adj basis re-check (add-back from consolidated net profit): median abs diff={d1.median():.5f} max={d1.max():.5f} "
        f"| (add-back from net profit attributable to parent) median abs diff={d2.median():.5f}")
    say(f"  minority non-missing obs={int(m.minority.notna().sum())}/{len(m)}  mean={m.minority.mean():.4f} "
        f"obs with |value|>1e-9 = {int((m.minority.abs() > 1e-9).sum())}")
    rows += [dict(item="adj_vs_consolidated_check_median_absdiff", value=float(d1.median())),
             dict(item="adj_vs_parent_check_median_absdiff", value=float(d2.median())),
             dict(item="minority_nonmissing", value=float(m.minority.notna().sum())),
             dict(item="minority_nonzero", value=float((m.minority.abs() > 1e-9).sum()))]

    # coefficient identity: b(net) = b(adj) - b(min) - 1 (after winsorising)
    rep = OP.run(df, "net_margin", MAIN, "joint")
    new = OP.run(df, "adj_margin", MAIN, "joint")
    mino = OP.run(df, "minority", MAIN, "joint")
    say("  coefficient identity b(net) ?= b(adj) - b(minority) - 1 (after per-variable winsorising):")
    for v in MAIN:
        bn = [r for r in rep if r["var"] == v][0]["coef"]
        ba = [r for r in new if r["var"] == v][0]["coef"]
        bm = [r for r in mino if r["var"] == v][0]["coef"]
        say(f"    {v:12s} b(net)={bn:+.3f}  b(adj)-b(min)-1={ba - bm - 1:+.3f}  diff={bn - (ba - bm - 1):+.3f}")
        rows.append(dict(item=f"bnet_{v}", value=float(bn)))
        rows.append(dict(item=f"badj_minus_bmin_minus1_{v}", value=float(ba - bm - 1)))

    # does the same relation hold exactly without winsorising?
    dfr = df.copy()
    rq2 = rq[["code", "year", "adj_margin", "minority"]].rename(columns={"adj_margin": "adj_raw", "minority": "min_raw"})
    h2 = pd.read_csv(DATA / "h2_panel.csv", dtype={"code": str, "year": int})
    raw = h2[h2.tier == "A"].merge(rq2, on=["code", "year"], how="left").dropna(
        subset=["net_margin", "adj_raw", "min_raw"] + MAIN).copy()
    rep_raw = OP.run(raw, "net_margin", MAIN, "joint_raw")
    new_raw = OP.run(raw, "adj_raw", MAIN, "joint_raw")
    min_raw = OP.run(raw, "min_raw", MAIN, "joint_raw")
    say("  same relation without winsorising (should hold exactly):")
    for v in MAIN:
        bn = [r for r in rep_raw if r["var"] == v][0]["coef"]
        ba = [r for r in new_raw if r["var"] == v][0]["coef"]
        bm = [r for r in min_raw if r["var"] == v][0]["coef"]
        say(f"    {v:12s} b(net)={bn:+.3f}  b(adj)-b(min)-1={ba - bm - 1:+.3f}  diff={bn - (ba - bm - 1):+.4f}")

    # B. test of the coefficient deviating from -1 (Wald, H0: b = -1)
    say("\n==== B. Test of the coefficient against -1 (H0: b = -1) ====")
    y, X, groups = OP.design(df, "net_margin", MAIN)
    b, u = R.ols(y, X)
    se1, se2 = R.cr1_se(X, u, groups), R.cr2_se(X, u, groups)
    G = len(set(groups))
    out = []
    for k, v in enumerate(MAIN, start=1):
        t1 = (b[k] + 1.0) / se1[k]
        p_n = 2 * (1 - st.norm.cdf(abs(t1)))
        p_t = 2 * (1 - st.t.cdf(abs(t1), G - 1))
        # wild cluster bootstrap under the constraint b=-1: y' = y + x, then test that the coefficient on x is 0
        yp = y + df[v].to_numpy(float)
        p_b = R.wild_bootstrap(yp, X, groups, k, t1, REPS, SEED)
        out.append(dict(var=v, coef=round(b[k], 4), se_cr1=round(se1[k], 4), diff_from_minus1=round(b[k] + 1, 4),
                        t=round(t1, 3), p_normal=round(p_n, 4), p_t_G1=round(p_t, 4), p_wild_boot=round(p_b, 4),
                        n=len(y), G=G))
        say(f"    {v:12s} b={b[k]:+.4f} se={se1[k]:.4f} b-(-1)={b[k] + 1:+.4f} t={t1:+.3f} "
            f"p_norm={p_n:.4f} p_t16={p_t:.4f} p_boot={p_b:.4f}")
    pd.DataFrame(out).to_csv(DATA / "stage2_coef_vs_minus1.csv", index=False, encoding="utf-8-sig")

    # D. 603099/2022 fallback row: re-estimate after dropping it
    say("\n==== D. Adjudication of the 603099/2022 fallback row ====")
    bad = (df.code == "603099") & (df.year == 2022)
    say(f"  row present in sample={int(bad.sum())}  values: net_margin={df.loc[bad, 'net_margin'].iloc[0]:.6f} "
        f"adj={df.loc[bad, 'adj_margin'].iloc[0]:.6f} minority={df.loc[bad, 'minority'].iloc[0]:.4f} "
        f"da={df.loc[bad, 'da_int'].iloc[0]:.4f} int={df.loc[bad, 'int_burden'].iloc[0]:.4f} "
        f"impair={df.loc[bad, 'impair'].iloc[0]:.4f}")
    dfe = df[~bad].copy()
    repe = OP.run(dfe, "net_margin", MAIN, "excl_603099_2022")
    out2 = []
    for a, c in zip(rep, repe):
        out2.append(dict(var=a["var"], coef_141=a["coef"], coef_140=c["coef"], se_141=a["se_cr1"], se_140=c["se_cr1"],
                         p_141=a["p_normal"], p_140=c["p_normal"], p_boot_140=c["p_boot"],
                         delta=round(c["coef"] - a["coef"], 4), n=c["n"], G=c["G"],
                         r2_within_141=a["r2_within"], r2_within_140=c["r2_within"]))
        say(f"    {a['var']:12s} n=141 coef={a['coef']:+.4f} (p={a['p_normal']:.4f}) | "
            f"n=140 coef={c['coef']:+.4f} (p={c['p_normal']:.4f}, boot p={c['p_boot']:.4f}) "
            f"Δ={c['coef'] - a['coef']:+.4f}  R2w {a['r2_within']:.3f}->{c['r2_within']:.3f}")
    pd.DataFrame(out2).to_csv(DATA / "stage2_excl_603099.csv", index=False, encoding="utf-8-sig")

    pd.DataFrame(rows).to_csv(DATA / "stage2_construction_audit.csv", index=False, encoding="utf-8-sig")

    # E. Appendix A six-column material: (1)-(3) net univariate, (4) net joint, (5) adj joint, (6) cfo joint
    say("\n==== E. Appendix A six-column material ====")
    single = []
    for v in MAIN:
        single += OP.run(df, "net_margin", [v], "single")
    cfo = OP.run(df, "cfo_margin", MAIN, "joint")
    apx = []
    for col, rs in (("(1)-(3) net single", single), ("(4) net joint", rep),
                    ("(5) adj joint", new), ("(6) cfo joint", cfo)):
        for r in rs:
            apx.append(dict(column=col, dep=r["dep"], var=r["var"], coef=r["coef"], se_cr1=r["se_cr1"],
                            p_cr1=r["p_normal"], p_t=r["p_t"], p_cr2=r["p_cr2"], p_wild_boot=r["p_boot"],
                            star=r["star_conservative4"], n=r["n"], G=r["G"], r2_within=r["r2_within"]))
            say(f"  {col:20s} {r['var']:12s} b={r['coef']:+.3f} se={r['se_cr1']:.3f} p={r['p_normal']:.4f} "
                f"boot={r['p_boot']:.3f} star={r['star_conservative4'] or '-':3s} n={r['n']} G={r['G']} "
                f"R2w={r['r2_within']:.3f}")
    pd.DataFrame(apx).to_csv(DATA / "stage2_appendix_a.csv", index=False, encoding="utf-8-sig")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rq1_sensitivity()
    reg_checks()
    AUD.mkdir(exist_ok=True)
    (AUD / "stage2_report.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    say("\nwritten: data/stage2_*.csv + audit/stage2_report.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
