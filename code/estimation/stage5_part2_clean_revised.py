# -*- coding: utf-8 -*-
"""Clean, reproducible re-estimation of Section 5.2 Part 2 (incremental R2 and CV AUC).
Runs against a specified sandbox data directory (argv[1]) and writes outputs only there.
"""
import sys, os
import numpy as np
import pandas as pd
import scipy.stats as st
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATA = sys.argv[1]
BURDENS = ['da_int', 'int_burden', 'impair', 'minority']

pan = pd.read_csv(os.path.join(DATA, 'panel_annual_2015_2025_v2.csv'), dtype={'code': str})
fc = pd.read_csv(os.path.join(DATA, 'fin_panel_clean.csv'), dtype={'code': str})

# Verify what pan['net_profit'] represents vs np_parent and consolidated net_profit
chk = pan.merge(fc[['code', 'year', 'np_parent', 'net_profit']].rename(columns={'net_profit': 'cons_np'}), on=['code', 'year'], how='inner')
m_par = (chk['net_profit'] - chk['np_parent']).abs().max()
m_con = (chk['net_profit'] - chk['cons_np']).abs().max()
print(f'[check] max|pan.net_profit - np_parent| = {m_par:.3f}, max|pan.net_profit - consolidated net_profit| = {m_con:.3f}')

pan = pan[(pan.year >= 2015) & (pan.year <= 2025)].sort_values(['code', 'year']).copy()
pan['g_rev'] = pan.groupby('code')['revenue'].transform(lambda s: s.pct_change(fill_method=None))
pan['g_np'] = pan.groupby('code')['net_profit'].transform(lambda s: s.pct_change(fill_method=None))

dec = pd.read_csv(os.path.join(DATA, 'rq2_decomp.csv'), dtype={'code': str, 'year': int}).sort_values(['code', 'year']).copy()
for c in BURDENS:
    dec['d_' + c] = dec.groupby('code')[c].transform(lambda s: s.diff())
dec = dec.rename(columns={'tier': 'tier_d'})
keep = ['code', 'year', 'tier_d'] + BURDENS + ['d_' + c for c in BURDENS]
m = pan.merge(dec[keep], on=['code', 'year'], how='inner')
a = m[m.tier_d == 'A'].copy()
a = a[~((a.code == '603099') & (a.year == 2022))].copy()

cols_yx = ['g_rev', 'g_np'] + ['d_' + c for c in BURDENS]
base_s = a.dropna(subset=cols_yx).copy()

cont_rows = []
# Spec M0: untouched (no winsorization/clipping)
# Spec M1: true 5%/95% quantile winsorization (clip at quantiles)
# Spec M2: true 1%/99% quantile winsorization (clip at quantiles)
# Legacy diagnostic: legacy clip(-5,5) to confirm exact reproduction of original script
specs = [
    ('M0_untouched', 'none'),
    ('M1_winsor_5_95', 'w5'),
    ('M2_winsor_1_99', 'w1'),
    ('LEGACY_clip_minus5_plus5', 'leg5'),
]
for label, mode in specs:
    s = base_s.copy()
    for c in cols_yx:
        if mode == 'w5':
            lo, hi = s[c].quantile([0.05, 0.95])
            s[c] = s[c].clip(lo, hi)
        elif mode == 'w1':
            lo, hi = s[c].quantile([0.01, 0.99])
            s[c] = s[c].clip(lo, hi)
        elif mode == 'leg5':
            s[c] = s[c].clip(-5, 5)
    y = s['g_np'].to_numpy(float)
    X1 = s[['g_rev']].to_numpy(float)
    X2 = s[['g_rev'] + ['d_' + c for c in BURDENS]].to_numpy(float)
    X3 = s[['d_' + c for c in BURDENS]].to_numpy(float)
    m1 = sm.OLS(y, sm.add_constant(X1)).fit()
    m2 = sm.OLS(y, sm.add_constant(X2)).fit()
    m3 = sm.OLS(y, sm.add_constant(X3)).fit()
    f = ((m1.ssr - m2.ssr) / len(BURDENS)) / (m2.ssr / m2.df_resid)
    df1, df2 = len(BURDENS), float(m2.df_resid)
    p_f = float(st.f.sf(f, df1, df2))
    row = dict(spec=label, n=len(s), r2_rev=m1.rsquared, r2_both=m2.rsquared, r2_burdens_only=m3.rsquared,
               delta_r2=m2.rsquared - m1.rsquared, delta_adj_r2=m2.rsquared_adj - m1.rsquared_adj,
               partial_F=float(f), df1=df1, df2=df2, partial_p=p_f)
    cont_rows.append(row)
    print(f"[{label}] n={len(s)} R2 rev={m1.rsquared:.6f} both={m2.rsquared:.6f} burdens_only={m3.rsquared:.6f} "
          f"dR2={row['delta_r2']:.6f} dAdjR2={row['delta_adj_r2']:.6f} F({int(df1)},{int(df2)})={f:.4f} p={p_f:.6f}")

cont_df = pd.DataFrame(cont_rows)
cont_df.to_csv(os.path.join(DATA, 'clean_cont_incremental.csv'), index=False, encoding='utf-8-sig')

# Binary logistic + paired CV AUC with per-fold arrays saved
s = a.dropna(subset=['g_rev', 'g_np'] + BURDENS).copy()
s['D'] = ((s.g_rev > 0) & (s.g_np < 0)).astype(int)
y = s['D'].to_numpy(int)
l1 = sm.Logit(y, sm.add_constant(s[['g_rev']].to_numpy(float))).fit(disp=0)
l2 = sm.Logit(y, sm.add_constant(s[['g_rev'] + BURDENS].to_numpy(float))).fit(disp=0)
l3 = sm.Logit(y, sm.add_constant(s[BURDENS].to_numpy(float))).fit(disp=0)
lr = float(2 * (l2.llf - l1.llf))
p_lr = float(st.chi2.sf(lr, len(BURDENS)))

rskf = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=20261112)
X1 = s[['g_rev']].to_numpy(float)
X2 = s[['g_rev'] + BURDENS].to_numpy(float)
X3 = s[BURDENS].to_numpy(float)
fold_rows = []
for fold_id, (tr, te) in enumerate(rskf.split(X1, y)):
    if len(np.unique(y[te])) < 2:
        continue
    rec = {'fold': fold_id}
    for name, X in [('rev', X1), ('both', X2), ('burdens', X3)]:
        pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=1.0))
        pipe.fit(X[tr], y[tr])
        p = pipe.predict_proba(X[te])[:, 1]
        rec['auc_' + name] = roc_auc_score(y[te], p)
    fold_rows.append(rec)

fdf = pd.DataFrame(fold_rows)
fdf['auc_diff_both_minus_rev'] = fdf['auc_both'] - fdf['auc_rev']
fdf.to_csv(os.path.join(DATA, 'clean_cv_auc_folds.csv'), index=False, encoding='utf-8-sig')

diff = fdf['auc_diff_both_minus_rev'].to_numpy(float)
n_d = len(diff)
mean_diff = float(np.mean(diff))
t_stat, p_t = st.ttest_1samp(diff, 0.0)
tcrit = float(st.t.ppf(0.975, n_d - 1))
se_diff = float(np.std(diff, ddof=1) / np.sqrt(n_d))
ci_lo = mean_diff - tcrit * se_diff
ci_hi = mean_diff + tcrit * se_diff

bin_summary = {
    'n': int(len(s)), 'n_divergent_D': int(y.sum()), 'base_rate': float(y.mean()),
    'pseudo_r2_rev': float(l1.prsquared), 'pseudo_r2_both': float(l2.prsquared), 'pseudo_r2_burdens_only': float(l3.prsquared),
    'lr_chi2': lr, 'lr_df': len(BURDENS), 'lr_p': p_lr,
    'cv_auc_rev': float(fdf['auc_rev'].mean()), 'cv_auc_both': float(fdf['auc_both'].mean()), 'cv_auc_burdens': float(fdf['auc_burdens'].mean()),
    'paired_diff_mean': mean_diff, 'paired_diff_ci95_lo': float(ci_lo), 'paired_diff_ci95_hi': float(ci_hi),
    'paired_t_df': n_d - 1, 'paired_t': float(t_stat), 'paired_p': float(p_t), 'n_folds': n_d,
}
pd.DataFrame([bin_summary]).to_csv(os.path.join(DATA, 'clean_binary_summary.csv'), index=False, encoding='utf-8-sig')
print('[binary summary]')
for k, v in bin_summary.items():
    print(f'  {k}: {v}')
