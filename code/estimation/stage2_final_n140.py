# -*- coding: utf-8 -*-
"""Stage 2 final re-estimation at n=140 (603099/2022 excluded).

Decision (2026-12-21): the regression sample coincides with the complete Tier A
decomposition sample.  One firm-year (603099/2022) lacks parent-attributable net
profit; its net margin had been computed on consolidated net profit, which is a
different profit concept from every other row.  The row is dropped, so n = 140,
G = 17 for every supplementary regression, the same sample as the decomposition.
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h2_op_layer as OP
import h2_robust as R

def _data_root(start):
    for q in [start] + list(start.parents):
        if (q / "data").is_dir():
            return q
    raise SystemExit("data/ directory not found above %s" % start)


ROOT = _data_root(Path(__file__).resolve().parent)
DATA = ROOT / "data"
OUT = DATA / "stage2_appendix_a_n140.csv"
REPORT = ROOT / "audit" / "stage2_report_n140.txt"
REPS, SEED = 999, 20261112
MAIN = ["da_int", "int_burden", "impair"]

_lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    _lines.append(s)


def main():
    df, gap0, clipped0 = OP.load()
    say(f"loaded n={len(df)} G={df.code.nunique()}  pre-exclusion identity gap={gap0:.3e}")
    # align da_int with the decomposition file (single authoritative source; the two files
    # differ only in the sign convention for negative reported amortisation lines, 3 rows)
    rq = pd.read_csv(DATA / "rq2_decomp.csv", dtype={"code": str, "year": int})
    df = df.merge(rq[["code", "year", "da_int"]].rename(columns={"da_int": "da_rq"}), on=["code", "year"], how="left")
    chg = df[df["da_rq"].sub(df["da_int"]).abs() > 1e-9]
    say(f"da_int aligned to rq2_decomp: rows changed = {len(chg)}")
    if len(chg):
        say(chg[["code", "year", "da_int", "da_rq"]].to_string())
    df["da_int"] = df["da_rq"]
    df = df.drop(columns=["da_rq"])
    gap_a = (df["adj_margin"] - df["minority"] - df["int_burden"] - df["impair"] - df["da_int"] - df["net_margin"]).abs().max()
    say(f"identity gap after alignment (n=141) = {gap_a:.3e}")
    drop = (df.code == "603099") & (df.year == 2022)
    say("dropping rows:", int(drop.sum()))
    df = df[~drop].reset_index(drop=True)
    say(f"final sample n={len(df)} G={df.code.nunique()}")
    gap = (df["adj_margin"] - df["minority"] - df["int_burden"] - df["impair"] - df["da_int"] - df["net_margin"]).abs().max()
    say(f"identity gap after exclusion (max abs) = {gap:.3e}")
    say("rows clipped at +/-5:", int(sum((df[c].astype(float).abs() > 5).sum() for c in ["net_margin", "adj_margin", "cfo_margin"] + MAIN)))
    # VIF
    X = df[MAIN].to_numpy(float)
    Xc = (X - X.mean(0)) / X.std(0, ddof=1)
    C = np.corrcoef(Xc.T)
    vif = np.diag(np.linalg.inv(C))
    say("VIF (n=140): " + ", ".join(f"{v:.2f}" for v in vif))
    say("corr matrix:\n" + np.array2string(C, precision=3))

    rows = []
    for tag, dep, indep in [("(1)-(3)", "net_margin", None), ("(4)", "net_margin", MAIN),
                            ("(5)", "adj_margin", MAIN), ("(6)", "cfo_margin", MAIN)]:
        if indep is None:
            for v in MAIN:
                rows += OP.run(df, dep, [v], f"{tag} single")
        else:
            rows += OP.run(df, dep, indep, tag)
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False, encoding="utf-8-sig")
    say("\nAppendix A (n=140) full:")
    say(out[["design", "dep", "var", "coef", "se_cr1", "p_normal", "p_t", "p_cr2", "p_boot", "star_conservative4", "n", "G", "r2_lsdv", "r2_within"]].to_string())

    # --- test H0: b = -1 on the joint net-margin equation (n=140)
    say("\nH0 b=-1 (joint net_margin, n=140):")
    y, Xm, groups = OP.design(df, "net_margin", MAIN)
    b, u = R.ols(y, Xm)
    se1 = R.cr1_se(Xm, u, groups)
    k = 3
    for j, v in enumerate(MAIN, start=1):
        t1 = (b[j] + 1.0) / se1[j]
        pn = 2 * (1 - st.norm.cdf(abs(t1)))
        pt = 2 * (1 - st.t.cdf(abs(t1), k * 0 + 16))
        yp = y + df[v].to_numpy(float)
        pb = R.wild_bootstrap(yp, Xm, groups, j, t1, REPS, SEED)
        say(f"{v:11s} b={b[j]:+.4f} se={se1[j]:.4f} b+1={b[j]+1:+.4f} t={t1:+.3f} p_n={pn:.4f} p_t16={pt:.4f} p_boot={pb:.4f}")

    # --- identity lock: b(net) = b(adj) - b(min) - 1
    say("\nIdentity lock at n=140 (joint equations):")
    bnet = {r["var"]: r["coef"] for r in OP.run(df, "net_margin", MAIN, "x")}
    badj = {r["var"]: r["coef"] for r in OP.run(df, "adj_margin", MAIN, "x")}
    bmin = {r["var"]: r["coef"] for r in OP.run(df, "minority", MAIN, "x")}
    for v in MAIN:
        say(f"{v:11s} b_net={bnet[v]:+.4f} b_adj={badj[v]:+.4f} b_min={bmin[v]:+.4f} "
            f"b_adj-b_min-1={badj[v]-bmin[v]-1:+.4f} diff={bnet[v]-(badj[v]-bmin[v]-1):+.4f}")
    say(f"minority: nonzero rows {int((df.minority!=0).sum())}/{len(df)}, mean {df.minority.mean():+.4f}")

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
