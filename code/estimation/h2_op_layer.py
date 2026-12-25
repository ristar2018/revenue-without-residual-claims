# -*- coding: utf-8 -*-
"""Regressions with the operating-layer margin as dependent variable (reviewer comment 3).

Table 5 column (1) regresses parent-attributable net margin on the three cost burdens entered
jointly (tools/build_h2.py). Because the burdens are components of that dependent variable,
coefficients of -1 would arise even if the burdens carried no information about the rest of the
income statement. Regressing the operating-layer margin (net profit + interest + impairment +
D&A, over revenue) on the same burdens removes the dependent variable's mechanical exposure.

Specification: identical to Table 5 column (1) -- A-level firms, firm and year fixed effects,
all variables winsorised at +/-5, firm-clustered standard errors with the small-sample
correction, and the four reference distributions of Appendix Table A7 (normal, t with G-1
degrees of freedom, CR2, wild cluster bootstrap-t with 999 Rademacher draws and the null
imposed, seed 20261112). Both the joint equation (as in Table 5) and single-regressor
equations are estimated.

Step 1 reproduces Table 5 columns (1)-(2) and Table A7 from the frozen panel; step 2 estimates
the operating-layer equations; step 3 checks the identity linking the two sets of coefficients.

Output: data/h2_op_layer.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as st

import h2_robust as R  # same folder: ols, cr1_se, cr2_se, wild_bootstrap

def _data_root(start):
    for q in [start] + list(start.parents):
        if (q / "data").is_dir():
            return q
    raise SystemExit("data/ directory not found above %s" % start)


ROOT = _data_root(Path(__file__).resolve().parent)
DATA = ROOT / "data"
OUT = DATA / "h2_op_layer.csv"
WINSOR, REPS, SEED = 5.0, 999, 20261112
MAIN = ["da_int", "int_burden", "impair"]
LABEL = {"da_int": "Depreciation intensity", "int_burden": "Interest burden", "impair": "Impairment burden"}


def load():
    h2 = pd.read_csv(DATA / "h2_panel.csv", dtype={"code": str, "year": int})
    rq = pd.read_csv(DATA / "rq2_decomp.csv", dtype={"code": str, "year": int})
    df = h2[h2["tier"] == "A"].merge(
        rq[["code", "year", "adj_margin", "minority"]], on=["code", "year"], how="left")
    df = df.dropna(subset=["net_margin", "adj_margin", "cfo_margin"] + MAIN).copy()
    gap = (df["adj_margin"] - df["minority"] - df["int_burden"] - df["impair"] - df["da_int"] - df["net_margin"]).abs().max()
    clipped = {c: int((df[c].astype(float).abs() > WINSOR).sum()) for c in ["net_margin", "adj_margin", "cfo_margin"] + MAIN}
    for c in ["net_margin", "adj_margin", "cfo_margin", "minority"] + MAIN:
        df[c] = df[c].astype(float).clip(-WINSOR, WINSOR)
    return df, gap, clipped


def demean(v, firms, years):
    """Two-way within transformation (firm and year means)."""
    v = pd.Series(v)
    d = pd.DataFrame({"v": v, "f": firms, "y": years})
    return (d["v"] - d.groupby("f")["v"].transform("mean") - d.groupby("y")["v"].transform("mean") + d["v"].mean()).to_numpy()


def design(df, dep, indep):
    firms, years = sorted(df["code"].unique()), sorted(df["year"].unique())
    D = []
    for _, r in df.iterrows():
        fi, yi = firms.index(r["code"]), years.index(r["year"])
        D.append([1.0 if fi - 1 == k else 0.0 for k in range(len(firms) - 1)]
                 + [1.0 if yi - 1 == k else 0.0 for k in range(len(years) - 1)])
    X = np.column_stack([np.ones(len(df)), df[indep].to_numpy(float), np.array(D)])
    return df[dep].to_numpy(float), X, list(df["code"])


def run(df, dep, indep, tag):
    y, X, groups = design(df, dep, indep)
    b, u = R.ols(y, X)
    se1, se2 = R.cr1_se(X, u, groups), R.cr2_se(X, u, groups)
    G = len(set(groups))
    r2_lsdv = 1 - float(u @ u) / float(((y - y.mean()) ** 2).sum())
    yw = demean(y, list(df["code"]), list(df["year"]))
    Xw = np.column_stack([demean(df[c].to_numpy(float), list(df["code"]), list(df["year"])) for c in indep])
    bw, uw = R.ols(yw, Xw)
    r2_within = 1 - float(uw @ uw) / float((yw @ yw))
    rows = []
    for k, v in enumerate(indep, start=1):
        t1, t2 = b[k] / se1[k], b[k] / se2[k]
        p_n = 2 * (1 - st.norm.cdf(abs(t1)))
        p_t = 2 * (1 - st.t.cdf(abs(t1), G - 1))
        p_c = 2 * (1 - st.t.cdf(abs(t2), G - 1))
        p_b = R.wild_bootstrap(y, X, groups, k, t1, REPS, SEED)
        pmax = max(p_n, p_t, p_c, p_b)
        star = "***" if pmax < 0.01 else "**" if pmax < 0.05 else "*" if pmax < 0.10 else ""
        rows.append(dict(design=tag, dep=dep, var=v, coef=round(b[k], 3), se_cr1=round(se1[k], 3),
                         p_normal=round(p_n, 3), p_t=round(p_t, 3), se_cr2=round(se2[k], 3),
                         p_cr2=round(p_c, 3), p_boot=round(p_b, 3), star_conservative4=star,
                         n=len(y), G=G, r2_lsdv=round(r2_lsdv, 3), r2_within=round(r2_within, 3),
                         within_coef_check=round(bw[k - 1], 3)))
    return rows


def show(rows, title):
    print(f"\n{title}")
    print(f"{'regressor':20s} {'coef':>8s} {'CR1 se':>7s} {'p normal':>8s} {'p t16':>6s} {'CR2 se':>7s} {'p CR2':>6s} "
          f"{'p boot':>6s} {'star':>4s} {'R2 lsdv':>7s} {'R2 within':>9s}")
    for r in rows:
        print(f"{LABEL[r['var']]:20s} {r['coef']:+8.3f} {r['se_cr1']:7.3f} {r['p_normal']:8.3f} {r['p_t']:6.3f} "
              f"{r['se_cr2']:7.3f} {r['p_cr2']:6.3f} {r['p_boot']:6.3f} {r['star_conservative4']:>4s} "
              f"{r['r2_lsdv']:7.3f} {r['r2_within']:9.3f}")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    df, gap, clipped = load()
    print(f"n = {len(df)}, firms = {df['code'].nunique()}, identity gap (unwinsorised) = {gap:.2e}")
    print("observations clipped at +/-5:", clipped)

    # step 1: reproduce Table 5 column (1) joint equation and Table A7
    rep = run(df, "net_margin", MAIN, "joint")
    show(rep, "Step 1 - Table 5 column (1) as estimated (three regressors entered jointly); dep = net margin")
    # F4 (2026-12-21): the hard-coded expected values formerly used for Table A7 came from the v1 panel (before the F1/F2 restatement, n=115) and are obsolete.
    # Replaced by a recomputable check: cross-agree with the corresponding spec row of data/h2_results.csv;
    # the old v1 values are printed for reference only and are no longer a stopping condition.
    V1 = {"da_int": (1.318, 0.496, 0.008),
          "int_burden": (-3.772, 1.901, 0.047),
          "impair": (-1.413, 0.647, 0.029)}
    ref = pd.read_csv(DATA / "h2_results.csv")
    ref = ref[ref["spec"] == "A级|net_margin|负担流量"].set_index("var")
    ok = True
    for r in rep:
        got = r["coef"]
        refv = float(ref.loc[r["var"], "coef"])
        good = abs(got - refv) <= 0.0015
        ok &= good
        print(f"  cross-check h2_results {r['var']:12s}: {'OK' if good else 'MISMATCH'} "
              f"op_layer={got:+.3f} h2_results={refv:+.3f}")
        v1 = V1[r["var"]]
        print(f"    [info] v1 (retired, n=115) coef={v1[0]:+.3f} se={v1[1]:.3f} p={v1[2]:.3f}  delta_coef={got - v1[0]:+.3f}")
    rep_single = []
    for v in MAIN:
        rep_single += run(df, "net_margin", [v], "single")
    show(rep_single, "Step 1b - single-regressor equations (NOT what Table 5 reports); dep = net margin")
    rep_cfo = run(df, "cfo_margin", MAIN, "joint")
    show(rep_cfo, "Step 1c - Table 5 column (2) as estimated (joint); dep = operating cash-flow margin")
    if not ok:
        print("h2_op_layer and h2_results disagree -- stop.")
        return 1

    # step 2: operating-layer margin as dependent variable
    new = run(df, "adj_margin", MAIN, "joint")
    show(new, "Step 2 - NEW: dep = operating-layer margin, three regressors jointly (comparable to Table 5 column (1))")
    new_single = []
    for v in MAIN:
        new_single += run(df, "adj_margin", [v], "single")
    show(new_single, "Step 2b - NEW: dep = operating-layer margin, single-regressor equations")

    # step 3: identity  net = adj - minority - int - imp - da  implies, for the joint equations,
    #         b(net, j) = b(adj, j) - b(minority, j) - 1
    mino = run(df, "minority", MAIN, "joint")
    print("\nStep 3 - identity check on joint coefficients: b(net) ?= b(adj) - b(minority) - 1")
    for v in MAIN:
        bn = [r for r in rep if r["var"] == v][0]["coef"]
        ba = [r for r in new if r["var"] == v][0]["coef"]
        bm = [r for r in mino if r["var"] == v][0]["coef"]
        print(f"  {v:12s}  b(net)={bn:+.3f}  b(adj)-b(min)-1={ba - bm - 1:+.3f}  b(adj)={ba:+.3f}  b(min)={bm:+.3f}  b(net)+1={bn + 1:+.3f}")

    pd.DataFrame(rep + rep_single + rep_cfo + new + new_single + mino).to_csv(OUT, index=False, encoding="utf-8-sig")
    print("\nwritten:", OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
