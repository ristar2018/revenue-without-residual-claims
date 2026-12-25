# -*- coding: utf-8 -*-
"""Stage 5 (Chapter 5) robustness re-estimation at n=140.

Every regression-based robustness figure that had been computed at n=141 is
recomputed here on the final sample (Tier A complete decomposition, 603099/2022
excluded, da_int aligned with rq2_decomp): n=140, G=17.

Part 1  Supplementary-regression robustness
        baseline (n=140) | leave-one-firm-out (17 fits) | period split
        2015-2018 / 2019-2024 | drop 2022 | drop 300144 & 000430 | add capex_int
        | all-tier sample (wide dropna and strict complete-case)
Part 2  Incremental explanatory content (growth of net profit on revenue growth,
        plus the four burdens), A-level sample with 603099/2022 excluded.

Outputs: data/stage5_robust_n140.csv, audit/stage5_robust_n140.txt
"""
from __future__ import annotations

import sys
import time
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
OUT = DATA / "stage5_robust_n140.csv"
REPORT = ROOT / "audit" / "stage5_robust_n140.txt"
REPS, SEED = 999, 20261112
MAIN = ["da_int", "int_burden", "impair"]
BURDENS = ["da_int", "int_burden", "impair", "minority"]

_lines: list[str] = []
_rows: list[dict] = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    _lines.append(s)


def n140():
    df, gap0, _ = OP.load()
    rq = pd.read_csv(DATA / "rq2_decomp.csv", dtype={"code": str, "year": int})
    df = df.merge(rq[["code", "year", "da_int"]].rename(columns={"da_int": "da_rq"}),
                  on=["code", "year"], how="left")
    df["da_int"] = df["da_rq"]
    df = df.drop(columns=["da_rq"])
    df = df[~((df.code == "603099") & (df.year == 2022))].reset_index(drop=True)
    return df


def fit(df, indep=MAIN, dep="net_margin", boot=False, tag=""):
    """One LSDV fit; returns per-regressor dicts."""
    y, X, g = OP.design(df, dep, indep)
    b, u = R.ols(y, X)
    se = R.cr1_se(X, u, g)
    G = len(set(g))
    out = []
    for k, v in enumerate(indep, start=1):
        t = b[k] / se[k]
        p_n = 2 * (1 - st.norm.cdf(abs(t)))
        p_t = 2 * (1 - st.t.cdf(abs(t), G - 1))
        pb = R.wild_bootstrap(y, X, g, k, t, REPS, SEED) if boot else np.nan
        out.append(dict(tag=tag, var=v, coef=b[k], se=se[k], t=t, p_normal=p_n,
                        p_t=p_t, p_boot=pb, n=len(y), G=G))
    return out


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    global _rows
    t0 = time.time()
    df = n140()
    say(f"[sample] n={len(df)}  G={df.code.nunique()}  years={df.year.min()}-{df.year.max()}")
    say(f"[clipping] rows with |x|>5 in net_margin/da_int/int_burden/impair: "
        f"{int(sum((df[c].abs() > 5).sum() for c in ['net_margin'] + MAIN))}")

    # ---------- baseline ----------
    say("\n== baseline (n=140) ==")
    base = fit(df, boot=True, tag="baseline")
    for r in base:
        say(f"  {r['var']:11s} {r['coef']:+8.4f} se {r['se']:.4f} t {r['t']:+6.2f} "
            f"p_n {r['p_normal']:.3f} p_t {r['p_t']:.3f} p_boot {r['p_boot']:.3f}")
    _rows += base

    # ---------- leave-one-firm-out ----------
    say("\n== leave-one-firm-out (17 fits) ==")
    codes = sorted(df.code.unique())
    loo = {v: [] for v in MAIN}
    for c in codes:
        sub = df[df.code != c].reset_index(drop=True)
        for r in fit(sub, tag=f"loo_drop_{c}"):
            loo[r["var"]].append(r)
    for v in MAIN:
        co = np.array([r["coef"] for r in loo[v]])
        sig = int(sum(abs(r["t"]) >= 2.0 for r in loo[v]))
        same = int((np.sign(co) == np.sign(base[MAIN.index(v)]["coef"])).sum())
        say(f"  {v:11s} range [{co.min():+.4f}, {co.max():+.4f}] median {np.median(co):+.4f} "
            f"same-sign {same}/17  |t|>=2 {sig}/17  "
            f"n={loo[v][0]['n']}")
        _rows.append(dict(tag="loo_summary", var=v, coef=float(np.median(co)), se=float(co.min()),
                          t=float(co.max()), p_normal=np.nan, p_t=np.nan, p_boot=np.nan,
                          n=loo[v][0]["n"], G=16))
        for r in loo[v]:
            _rows.append(r)

    # ---------- period split ----------
    say("\n== period split ==")
    for tag, lo, hi in (("period_2015_2018", 2015, 2018), ("period_2019_2024", 2019, 2024)):
        sub = df[(df.year >= lo) & (df.year <= hi)].reset_index(drop=True)
        rs = fit(sub, tag=tag)
        say(f"  {tag}: n={len(sub)} G={sub.code.nunique()}  " + "  ".join(
            f"{r['var']}={r['coef']:+.3f}(t={r['t']:+.2f},p={r['p_normal']:.3f})" for r in rs))
        _rows += rs

    # ---------- drop 2022 ----------
    say("\n== drop 2022 ==")
    sub = df[df.year != 2022].reset_index(drop=True)
    rs = fit(sub, tag="drop_2022")
    say(f"  n={len(sub)} G={sub.code.nunique()}  " + "  ".join(
        f"{r['var']}={r['coef']:+.3f}(t={r['t']:+.2f},p={r['p_normal']:.3f})" for r in rs))
    _rows += rs

    # ---------- drop 300144 and 000430 ----------
    say("\n== drop 300144 and 000430 ==")
    sub = df[~df.code.isin(["300144", "000430"])].reset_index(drop=True)
    rs = fit(sub, tag="drop_300144_000430")
    say(f"  n={len(sub)} G={sub.code.nunique()}  " + "  ".join(
        f"{r['var']}={r['coef']:+.3f}(t={r['t']:+.2f},p={r['p_normal']:.3f})" for r in rs))
    _rows += rs

    # ---------- add capex_int ----------
    say("\n== add capex_int control ==")
    sub = df.dropna(subset=MAIN + ["capex_int"]).reset_index(drop=True)
    rs = fit(sub, indep=MAIN + ["capex_int"], tag="with_capex")
    say(f"  n={len(sub)}  " + "  ".join(
        f"{r['var']}={r['coef']:+.3f}(t={r['t']:+.2f},p={r['p_normal']:.3f})" for r in rs))
    _rows += rs

    # ---------- all-tier sample ----------
    say("\n== all-tier sample ==")
    h2 = pd.read_csv(DATA / "h2_panel.csv", dtype={"code": str, "year": int})
    rq = pd.read_csv(DATA / "rq2_decomp.csv", dtype={"code": str, "year": int})
    h2 = h2.merge(rq[["code", "year", "da_int", "complete"]].rename(columns={"da_int": "da_rq"}),
                  on=["code", "year"], how="left")
    h2["da_int"] = h2["da_rq"].fillna(h2["da_int"])
    h2 = h2.dropna(subset=["net_margin"] + MAIN).copy()
    for c in ["net_margin"] + MAIN:
        h2[c] = h2[c].astype(float).clip(-5, 5)
    say(f"  all-tier n={len(h2)} G={h2.code.nunique()} tiers={h2.tier.value_counts().to_dict()}")
    rs = fit(h2.reset_index(drop=True), tag="all_tier")
    say("  " + "  ".join(f"{r['var']}={r['coef']:+.3f}(t={r['t']:+.2f},p={r['p_normal']:.3f})" for r in rs))
    _rows += rs

    say("\n== all-tier sample excluding 603099/2022 ==")
    h2b = h2[~((h2.code == "603099") & (h2.year == 2022))].reset_index(drop=True)
    rs = fit(h2b, tag="all_tier_excl_603099_2022")
    say(f"  n={len(h2b)} G={h2b.code.nunique()}  " + "  ".join(
        f"{r['var']}={r['coef']:+.3f}(t={r['t']:+.2f},p={r['p_normal']:.3f})" for r in rs))
    _rows += rs

    say("\n== all-tier sample, strict complete-case (rq2_decomp.complete == True) ==")
    h2c = h2[h2.complete == True].reset_index(drop=True)
    rs = fit(h2c, tag="all_tier_complete")
    say(f"  n={len(h2c)} G={h2c.code.nunique()}  " + "  ".join(
        f"{r['var']}={r['coef']:+.3f}(t={r['t']:+.2f},p={r['p_normal']:.3f})" for r in rs))
    _rows += rs

    pd.DataFrame(_rows).to_csv(OUT, index=False, encoding="utf-8-sig")

    # ================= Part 2: incremental explanatory content =================
    say("\n== Part 2: incremental explanatory content (A-level, 603099/2022 excluded) ==")
    pan = pd.read_csv(DATA / "panel_annual_2015_2025_v2.csv", dtype={"code": str})
    pan = pan[(pan.year >= 2015) & (pan.year <= 2025)].sort_values(["code", "year"]).copy()
    pan["g_rev"] = pan.groupby("code")["revenue"].transform(lambda s: s.pct_change(fill_method=None))
    pan["g_np"] = pan.groupby("code")["net_profit"].transform(lambda s: s.pct_change(fill_method=None))
    dec = pd.read_csv(DATA / "rq2_decomp.csv", dtype={"code": str, "year": int}).sort_values(["code", "year"]).copy()
    for c in BURDENS:
        dec["d_" + c] = dec.groupby("code")[c].transform(lambda s: s.diff())
    dec = dec.rename(columns={"tier": "tier_d"})
    keep = ["code", "year", "tier_d"] + BURDENS + ["d_" + c for c in BURDENS]
    m = pan.merge(dec[keep], on=["code", "year"], how="inner")
    a = m[(m.tier_d == "A")].copy()
    excl = (a.code == "603099") & (a.year == 2022)
    say(f"  A-level merged rows: {len(a)}; rows at 603099/2022: {int(excl.sum())}")
    a = a[~excl].copy()
    say(f"  A-level after exclusion: {len(a)}")

    import statsmodels.api as sm
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import RepeatedStratifiedKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    def cv_auc(X, y, repeats=20, folds=5):
        rskf = RepeatedStratifiedKFold(n_splits=folds, n_repeats=repeats, random_state=20261112)
        aucs = []
        for tr, te in rskf.split(X, y):
            pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=1.0))
            pipe.fit(X[tr], y[tr])
            p = pipe.predict_proba(X[te])[:, 1]
            if len(np.unique(y[te])) < 2:
                continue
            aucs.append(roc_auc_score(y[te], p))
        return float(np.mean(aucs)), float(np.std(aucs))

    inc_rows = []
    for trim, tg in ((5.0, "winsor5"), (None, "trim1_99")):
        s = a.dropna(subset=["g_rev", "g_np"] + ["d_" + c for c in BURDENS]).copy()
        cols = ["g_rev", "g_np"] + ["d_" + c for c in BURDENS]
        if trim:
            for c in cols:
                s[c] = s[c].clip(-trim, trim)
        else:
            for c in cols:
                lo, hi = s[c].quantile([0.01, 0.99])
                s[c] = s[c].clip(lo, hi)
        y = s["g_np"].to_numpy(float)
        m1 = sm.OLS(y, sm.add_constant(s[["g_rev"]].to_numpy(float))).fit()
        m2 = sm.OLS(y, sm.add_constant(s[["g_rev"] + ["d_" + c for c in BURDENS]].to_numpy(float))).fit()
        m3 = sm.OLS(y, sm.add_constant(s[["d_" + c for c in BURDENS]].to_numpy(float))).fit()
        f = ((m1.ssr - m2.ssr) / len(BURDENS)) / (m2.ssr / m2.df_resid)
        p_f = float(1 - st.f.cdf(f, len(BURDENS), m2.df_resid))
        say(f"  [A continuous/{tg}] n={len(s)} R2 rev={m1.rsquared:.4f} rev+b={m2.rsquared:.4f} "
            f"b_only={m3.rsquared:.4f} dR2={m2.rsquared - m1.rsquared:+.4f} "
            f"dAdjR2={m2.rsquared_adj - m1.rsquared_adj:+.4f} partialF p={p_f:.4f}")
        inc_rows.append(dict(design="A_continuous", trim=tg, n=len(s), r2_rev=m1.rsquared,
                             r2_both=m2.rsquared, r2_burdens_only=m3.rsquared,
                             delta_r2=m2.rsquared - m1.rsquared,
                             delta_adj_r2=m2.rsquared_adj - m1.rsquared_adj, partial_f_p=p_f))

    s = a.dropna(subset=["g_rev", "g_np"] + BURDENS).copy()
    s["D"] = ((s.g_rev > 0) & (s.g_np < 0)).astype(int)
    y = s["D"].to_numpy(int)
    l1 = sm.Logit(y, sm.add_constant(s[["g_rev"]].to_numpy(float))).fit(disp=0)
    l2 = sm.Logit(y, sm.add_constant(s[["g_rev"] + BURDENS].to_numpy(float))).fit(disp=0)
    l3 = sm.Logit(y, sm.add_constant(s[BURDENS].to_numpy(float))).fit(disp=0)
    lr = 2 * (l2.llf - l1.llf)
    p_lr = float(1 - st.chi2.cdf(lr, len(BURDENS)))
    a1, _ = cv_auc(s[["g_rev"]].to_numpy(float), y)
    a2, _ = cv_auc(s[["g_rev"] + BURDENS].to_numpy(float), y)
    a3, _ = cv_auc(s[BURDENS].to_numpy(float), y)
    say(f"  [B binary] n={len(s)} decoupled={int(y.sum())} ({y.mean():.1%}) "
        f"pseudoR2 rev={l1.prsquared:.4f} rev+b={l2.prsquared:.4f} b_only={l3.prsquared:.4f} "
        f"LR chi2={lr:.3f} p={p_lr:.4f}  CV-AUC rev={a1:.3f} rev+b={a2:.3f} b_only={a3:.3f}")
    inc_rows.append(dict(design="B_binary", trim="none", n=len(s), n_decoupled=int(y.sum()),
                         base_rate=y.mean(), pseudo_r2_rev=l1.prsquared,
                         pseudo_r2_both=l2.prsquared, pseudo_r2_burdens_only=l3.prsquared,
                         lr_chi2=lr, lr_p=p_lr, cv_auc_rev=a1, cv_auc_both=a2, cv_auc_burdens_only=a3))
    pd.DataFrame(inc_rows).to_csv(DATA / "stage5_incremental_n140.csv", index=False, encoding="utf-8-sig")

    say(f"\nelapsed {time.time() - t0:.1f}s")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(_lines) + "\n", encoding="utf-8")
    say("written:", OUT.name, "|", REPORT.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
