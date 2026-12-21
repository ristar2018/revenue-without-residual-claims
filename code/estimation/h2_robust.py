# -*- coding: utf-8 -*-
"""H2 主检验的推断稳健性（审稿人主要问题 9：17 个企业簇太少）。

被检验的规格与 build_h2.py 完全一致：
    net_margin ~ da_int + int_burden + impair
    企业固定效应 + 年份固定效应（LSDV），两端 ±5 缩尾，A 级 17 家
基准：按企业聚类稳健标准误（CR1）

四项补充推断：
  (1) CR2（Imbens–Kolesár 偏差修正线性化）标准误
  (2) wild cluster bootstrap-t，Rademacher 权重，999 次，施加原假设（WCR）
  (3) 逐家 leave-one-firm-out（17 次），看系数区间与显著性是否由单家驱动
  (4) 主规格加 capex_int 控制（排除"资本开支规模"这一竞争解释）

输出：data/h2_robust.csv
退出码：0 正常；1 输入缺失
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

def _data_root(start):
    for q in [start] + list(start.parents):
        if (q / "data").is_dir():
            return q
    raise SystemExit("data/ directory not found above %s" % start)


ROOT = _data_root(Path(__file__).resolve().parent)
PANEL = ROOT / "data" / "h2_panel.csv"
OUT = ROOT / "data" / "h2_robust.csv"

DEP = "net_margin"
MAIN = ["da_int", "int_burden", "impair"]
SEED = 20261112
REPS = 999
WINSOR = 5.0


def load_rows(add_capex: bool = False):
    df = pd.read_csv(PANEL, dtype={"code": str, "year": str})
    df = df[df.tier == "A"].copy()
    indep = MAIN + (["capex_int"] if add_capex else [])
    need = [DEP] + indep
    df = df.dropna(subset=need)
    for c in need:
        df[c] = df[c].astype(float).clip(-WINSOR, WINSOR)
    return df, indep


def design(df: pd.DataFrame, indep: list[str]):
    """LSDV：常数 + indep + 企业虚拟（去掉第一家）+ 年份虚拟（去掉第一年）。"""
    firms = sorted(df.code.unique())
    years = sorted(df.year.unique())
    D = []
    for _, r in df.iterrows():
        fi = firms.index(r.code)
        yi = years.index(r.year)
        row = [1.0 if fi > 0 and fi - 1 == k else 0.0 for k in range(len(firms) - 1)]
        row += [1.0 if yi > 0 and yi - 1 == k else 0.0 for k in range(len(years) - 1)]
        D.append(row)
    X = np.column_stack([np.ones(len(df)), df[indep].to_numpy(float), np.array(D)])
    y = df[DEP].to_numpy(float)
    return y, X, list(df.code)


def cr1_se(X: np.ndarray, u: np.ndarray, groups: list[str], small_sample: bool = True) -> np.ndarray:
    """CR1 聚类稳健标准误；small_sample=True 时乘 statsmodels 同款校正
    sqrt(G/(G-1) * (n-1)/(n-k))，以便与稿件中的 se 逐位对齐。"""
    XtX_inv = np.linalg.pinv(X.T @ X)
    meat = np.zeros((X.shape[1], X.shape[1]))
    g = np.array(groups)
    for c in np.unique(g):
        m = g == c
        s = X[m].T @ u[m]
        meat += np.outer(s, s)
    V = XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.maximum(np.diag(V), 0.0))
    if small_sample:
        G, n, k = len(np.unique(g)), X.shape[0], X.shape[1]
        se = se * np.sqrt(G / (G - 1) * (n - 1) / (n - k))
    return se


def cr2_se(X: np.ndarray, u: np.ndarray, groups: list[str]) -> np.ndarray:
    """Imbens–Kolesár CR2：对每个簇用 (I − H_gg)^{-1/2} 调整残差。"""
    XtX_inv = np.linalg.pinv(X.T @ X)
    meat = np.zeros((X.shape[1], X.shape[1]))
    g = np.array(groups)
    for c in np.unique(g):
        m = g == c
        Xg, ug = X[m], u[m]
        Hgg = Xg @ XtX_inv @ Xg.T
        ev, V = np.linalg.eigh(np.eye(len(ug)) - Hgg)
        ev = np.maximum(ev, 1e-8)
        A = V @ np.diag(ev ** -0.5) @ V.T
        s = Xg.T @ (A @ ug)
        meat += np.outer(s, s)
    Vm = XtX_inv @ meat @ XtX_inv
    return np.sqrt(np.maximum(np.diag(Vm), 0.0))


def ols(y: np.ndarray, X: np.ndarray):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b, y - X @ b


def wild_bootstrap(y, X, groups, j: int, t_obs: float, reps: int = REPS, seed: int = SEED):
    """施加原假设的 wild cluster bootstrap-t（WCR），Rademacher 权重。"""
    rng = np.random.default_rng(seed)
    keep = [k for k in range(X.shape[1]) if k != j]
    Xr = X[:, keep]
    br, _ = ols(y, Xr)
    ur = y - Xr @ br                       # 受约束残差
    g = np.array(groups)
    uniq = np.unique(g)
    cnt = 0
    for _ in range(reps):
        w = rng.choice([-1.0, 1.0], size=len(uniq))
        wmap = dict(zip(uniq, w))
        wv = np.array([wmap[c] for c in g])
        ystar = Xr @ br + ur * wv
        bstar, ustar = ols(ystar, X)
        se = cr1_se(X, ustar, groups)
        if se[j] <= 0:
            continue
        if abs(bstar[j] / se[j]) >= abs(t_obs):
            cnt += 1
    return cnt / reps


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not PANEL.exists():
        print("缺输入:", PANEL)
        return 1

    df, indep = load_rows()
    y, X, groups = design(df, indep)
    b, u = ols(y, X)
    se1 = cr1_se(X, u, groups)
    se2 = cr2_se(X, u, groups)
    names = ["const"] + indep + ["FE"]
    out = []

    print(f"[基准] n={len(y)}  企业={df.code.nunique()}  参数={X.shape[1]}")
    print(f"{'变量':12s} {'系数':>9s} {'CR1 se':>8s} {'t':>7s} {'p':>7s} {'CR2 se':>8s} {'t':>7s}")
    from scipy import stats as st
    G = df.code.nunique()
    for k, v in enumerate(indep, start=1):
        t1 = b[k] / se1[k]
        t2 = b[k] / se2[k]
        dfree = G - 1
        p1 = 2 * (1 - st.norm.cdf(abs(t1)))          # 稿件口径：正态近似
        p1t = 2 * (1 - st.t.cdf(abs(t1), dfree))     # 更保守：t(G−1)
        p2 = 2 * (1 - st.t.cdf(abs(t2), dfree))
        print(f"{v:12s} {b[k]:+9.4f} {se1[k]:8.4f} {t1:+7.3f} {p1:7.4f} "
              f"(t16 {p1t:6.4f})  {se2[k]:8.4f} {t2:+7.3f} ({p2:.4f})")
        out.append(dict(test="baseline_CR1", var=v, coef=round(b[k], 4), se=round(se1[k], 4),
                        t=round(t1, 3), p=round(p1, 4), n=len(y), G=G))
        out.append(dict(test="baseline_CR1_tG1", var=v, coef=round(b[k], 4), se=round(se1[k], 4),
                        t=round(t1, 3), p=round(p1t, 4), n=len(y), G=G))
        out.append(dict(test="CR2", var=v, coef=round(b[k], 4), se=round(se2[k], 4),
                        t=round(t2, 3), p=round(p2, 4), n=len(y), G=G))

    print("\n[wild cluster bootstrap-t] 999 次，Rademacher，施加原假设")
    for k, v in enumerate(indep, start=1):
        t1 = b[k] / se1[k]
        p_wb = wild_bootstrap(y, X, groups, k, t1)
        print(f"  {v:12s} t={t1:+.3f}  p_boot={p_wb:.3f}")
        out.append(dict(test="wild_cluster_bootstrap", var=v, coef=round(b[k], 4),
                        se=round(se1[k], 4), t=round(t1, 3), p=round(p_wb, 3),
                        n=len(y), G=G))

    print("\n[leave-one-firm-out] 17 次")
    for k, v in enumerate(indep, start=1):
        ests, sig = [], 0
        for c in sorted(df.code.unique()):
            sub = df[df.code != c]
            ys, Xs, gs = design(sub, indep)
            bs, us = ols(ys, Xs)
            ses = cr1_se(Xs, us, gs)
            tt = bs[k] / ses[k]
            ests.append(bs[k])
            if abs(tt) >= 2.0:
                sig += 1
        ests = np.array(ests)
        print(f"  {v:12s} 区间[{ests.min():+.4f}, {ests.max():+.4f}]  "
              f"中位 {np.median(ests):+.4f}  同号 {int((np.sign(ests) == np.sign(b[k])).sum())}/17  "
              f"|t|>=2 的轮数 {sig}/17")
        out.append(dict(test="leave_one_firm_out", var=v, coef=round(float(np.median(ests)), 4),
                        se="", t="", p=f"{sig}/17", n=len(y) - 6, G=G - 1))
        out.append(dict(test="loo_range", var=v, coef=round(float(ests.min()), 4),
                        se=round(float(ests.max()), 4), t="", p="", n=len(y), G=G))

    print("\n[加 capex_int 控制]")
    df2, indep2 = load_rows(add_capex=True)
    y2, X2, g2 = design(df2, indep2)
    b2, u2 = ols(y2, X2)
    se2b = cr1_se(X2, u2, g2)
    for k, v in enumerate(indep2, start=1):
        t2 = b2[k] / se2b[k]
        p2 = 2 * (1 - st.norm.cdf(abs(t2)))
        p2t = 2 * (1 - st.t.cdf(abs(t2), G - 1))
        print(f"  {v:12s} {b2[k]:+9.4f}  se={se2b[k]:7.4f}  t={t2:+6.3f}  "
              f"p={p2:.4f} (t16 {p2t:.4f})  (n={len(y2)})")
        out.append(dict(test="with_capex_control", var=v, coef=round(b2[k], 4), se=round(se2b[k], 4),
                        t=round(t2, 3), p=round(p2, 4), n=len(y2), G=G))

    print("\n[分期估计] 2019 年新金融工具/新租赁准则施行，计量口径前后不可比")
    for tag, lo, hi in (("2015-2018", "2015", "2018"), ("2019-2024", "2019", "2024"),
                        ("全期", "2015", "2024")):
        sub = df[(df.year >= lo) & (df.year <= hi)]
        if len(sub) < 40:
            print(f"  {tag}: n={len(sub)} 太少")
            continue
        ys, Xs, gs = design(sub, indep)
        bs, us = ols(ys, Xs)
        ses = cr1_se(Xs, us, gs)
        parts = []
        for k, v in enumerate(indep, start=1):
            tk = bs[k] / ses[k]
            pk = 2 * (1 - st.norm.cdf(abs(tk)))
            parts.append(f"{v}={bs[k]:+.3f}(t={tk:+.2f},p={pk:.3f})")
            out.append(dict(test=f"period_{tag}", var=v, coef=round(bs[k], 4), se=round(ses[k], 4),
                            t=round(tk, 3), p=round(pk, 4), n=len(ys), G=sub.code.nunique()))
        print(f"  {tag}: n={len(ys)} 企业={sub.code.nunique()}  " + "  ".join(parts))

    pd.DataFrame(out).to_csv(OUT, index=False, encoding="utf-8-sig")
    print("\n写出", OUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
