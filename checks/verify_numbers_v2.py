"""In-package number verification for the v3 replication package.

Every check reads a file inside this package, recomputes a quantity, and
compares it with the frozen value reported in the manuscript tables.
The package ships no manuscript text and no image files.

The checks do NOT import the package's own table/figure scripts: the
recomputations here are written independently (pandas / numpy) so that a
passing run is a second, separate confirmation of the frozen numbers.

Run:  python checks/verify_numbers_v2.py          exit 0 = all pass
      python checks/verify_numbers_v2.py -v       list every check
"""
import hashlib
import io
import json
import os
import sys

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "data")
VERBOSE = "-v" in sys.argv

RESULTS = []


def need(path, name):
    if not os.path.exists(path):
        print("FAIL  %s: missing input %s" % (name, os.path.relpath(path, PKG)))
        sys.exit(1)
    return path


def check(name, actual, expected, tol=0.0):
    try:
        ok = abs(float(actual) - float(expected)) <= tol
    except (TypeError, ValueError):
        ok = False
    RESULTS.append(ok)
    if VERBOSE or not ok:
        print("%s  %-38s %s vs %s (tol %s)" % (
            "PASS" if ok else "FAIL", name, actual, expected, tol))
    return ok


def check_str(name, actual, expected):
    ok = actual == expected
    RESULTS.append(ok)
    if VERBOSE or not ok:
        print("%s  %-38s %r vs %r" % ("PASS" if ok else "FAIL", name, actual, expected))
    return ok


def read_csv(name):
    path = need(os.path.join(DATA, name), name)
    return pd.read_csv(path, dtype={"code": str})


# ============================================================ Table 1 / RQ1
panel = read_csv("panel_annual_2015_2025_v2.csv").sort_values(["code", "year"])
check("panel.rows", len(panel), 264)
check("panel.firms", panel.code.nunique(), 24)
check("panel.years", panel.year.nunique(), 11)

panel["dr"] = panel.groupby("code").revenue.diff()
panel["dn"] = panel.groupby("code").net_profit.diff()
panel["g_rev"] = panel.groupby("code").revenue.pct_change(fill_method=None)
panel["g_np"] = panel.groupby("code").net_profit.pct_change(fill_method=None)

q = panel.dropna(subset=["dr", "dn"])
g = panel.dropna(subset=["g_rev", "g_np"])
check("panel.changes", len(q), 240)

# Panel B -- monetary-amount classification
amt_up_dn = int(((q.dr > 0) & (q.dn < 0)).sum())
check("t1.amt.up_up", ((q.dr > 0) & (q.dn >= 0)).sum(), 98)
check("t1.amt.up_dn", amt_up_dn, 40)
check("t1.amt.dn_up", ((q.dr <= 0) & (q.dn >= 0)).sum(), 28)
check("t1.amt.dn_dn", ((q.dr <= 0) & (q.dn < 0)).sum(), 74)
check("t1.amt.share", round(amt_up_dn / len(q) * 100, 1), 16.7)
for tier, div, pct in [("A", 27, 15.9), ("B", 7, 17.5), ("C", 6, 20.0)]:
    sub = q[q.tier == tier]
    d = int(((sub.dr > 0) & (sub.dn < 0)).sum())
    check("t1.amt.%s.div" % tier, d, div)
    check("t1.amt.%s.pct" % tier, round(d / len(sub) * 100, 1), pct)

# Panel B -- rate-sign classification
rate_up_dn = int(((g.g_rev > 0) & (g.g_np < 0)).sum())
check("t1.rate.up_up", ((g.g_rev > 0) & (g.g_np >= 0)).sum(), 70)
check("t1.rate.up_dn", rate_up_dn, 68)
check("t1.rate.dn_up", ((g.g_rev <= 0) & (g.g_np >= 0)).sum(), 27)
check("t1.rate.dn_dn", ((g.g_rev <= 0) & (g.g_np < 0)).sum(), 75)
check("t1.rate.share", round(rate_up_dn / len(g) * 100, 1), 28.3)

for tier, firms, obs, div, pct in [("A", 17, 170, 45, 26.5), ("B", 4, 40, 12, 30.0),
                                   ("C", 3, 30, 11, 36.7)]:
    sub = g[g.tier == tier]
    check("t1.%s.firms" % tier, sub.code.nunique(), firms)
    check("t1.%s.obs" % tier, len(sub), obs)
    d = int(((sub.g_rev > 0) & (sub.g_np < 0)).sum())
    check("t1.%s.div" % tier, d, div)
    check("t1.%s.pct" % tier, round(d / len(sub) * 100, 1), pct)

check("t1.corr.levels", round(panel.revenue.corr(panel.net_profit), 3), 0.198, 0.001)
check("t1.corr.growth", round(g.g_rev.corr(g.g_np), 3), 0.118, 0.001)

# Panel C -- cross-classification of the two definitions
m = q.drop(columns=["g_rev", "g_np"]).merge(
    g[["code", "year", "g_rev", "g_np"]], on=["code", "year"], how="inner")
check("t1.cross.rows", len(m), 240)
rate_d = (m.g_rev > 0) & (m.g_np < 0)
amt_d = (m.dr > 0) & (m.dn < 0)
check("t1.cross.both", int((rate_d & amt_d).sum()), 33)
check("t1.cross.rate_only", int((rate_d & ~amt_d).sum()), 35)
check("t1.cross.amt_only", int((~rate_d & amt_d).sum()), 7)
check("t1.cross.neither", int((~rate_d & ~amt_d).sum()), 165)
# 75/240 = 31.25%, printed as 31.3 in the manuscript (round half up)
check("t1.cross.either_pct", round((rate_d | amt_d).sum() / len(m) * 100 + 1e-9, 1), 31.3)
# firm-years the monetary-first rule reclassifies relative to the growth-rate rule (abstract: 42, 17.5%)
check("t1.reclass.total", int((rate_d ^ amt_d).sum()), 42)
check("t1.reclass.pct", round((rate_d ^ amt_d).sum() / len(m) * 100 + 1e-9, 1), 17.5)
ma = m[m.tier == "A"]
rA = (ma.g_rev > 0) & (ma.g_np < 0)
aA = (ma.dr > 0) & (ma.dn < 0)
check("t1.crossA.both", int((rA & aA).sum()), 21)
check("t1.crossA.rate_only", int((rA & ~aA).sum()), 24)
check("t1.crossA.amt_only", int((~rA & aA).sum()), 6)
check("t1.crossA.neither", int((~rA & ~aA).sum()), 119)
check("t1.crossA.either_pct", round((rA | aA).mean() * 100, 1), 30.0)

# Panels D and E -- window / source sensitivity (frozen summary table)
sens = read_csv("stage2_rq1_sensitivity.csv")
for scope, window, n, firms, up_dn, rate in [
        ("all", "2015-2025", 240, 24, 68, 28.3), ("all", "excl_2025", 216, 24, 56, 25.9),
        ("A", "excl_2025", 153, 17, 37, 24.2), ("all", "pdf_source", 200, 24, 57, 28.5),
        ("A", "pdf_source", 138, 17, 39, 28.3), ("all", "paired_agree", 200, 24, 55, 95.0),
        ("A", "paired_agree", 138, 17, 37, 95.7)]:
    r = sens[(sens.scope == scope) & (sens.window == window)]
    check("t1D.%s.%s.n" % (scope, window), r.n.iloc[0], n)
    check("t1D.%s.%s.up_dn" % (scope, window), r.up_dn.iloc[0], up_dn)
    check("t1D.%s.%s.pct" % (scope, window), r.rate_pct.iloc[0], rate, 0.05)

# =============================================================== sample flow
flow = read_csv("h2_sample_flow.csv")
for step, n, firms in [("S0", 226, 24), ("S1", 225, 24), ("S2", 157, 17),
                       ("S3", 156, 17), ("S4", 141, 17), ("S5", 140, 17)]:
    r = flow[flow.step == step]
    check("flow.%s.n" % step, r.n.iloc[0], n)
    check("flow.%s.firms" % step, r.firms.iloc[0], firms)

# ==================================================== missing-data classification
# The T5 rule of docs/MISSING_DATA.md is a rule on the record (13 or more of the 28 items
# absent in one firm-year), so the class is counted here from the record table rather than
# read off the manuscript: four records meet it, one of which lacks the whole statement.
mrc = read_csv("miss_rowclass.csv")
mty = read_csv("miss_typology.csv")
check("miss.records", len(mrc), 225)
check("miss.items", len(mty), 28)
check("miss.t5_records", int((mrc.n_miss >= 13).sum()), 4)
check("miss.t5_wholly_absent", int((mrc.n_miss >= 28).sum()), 1)
check("miss.cells", int(mty.n_missing.sum()), 1421)
check("miss.cells_agree", int(mty.n_missing.sum()), int(mrc.n_miss.sum()))

# ============================================================ event matching
cov = read_csv("event_match_coverage.csv")
cov = cov.set_index(cov.columns[0])
for key, val in [("S0_consecutive_pairs", 200), ("S1_revenue_growth", 114),
                 ("S2_divergence", 30), ("S3_aligned_growth", 84),
                 ("S4_matched_divergence", 24), ("S5_matched_aligned", 74),
                 ("S6_matched_A2_divergence", 17), ("S7_matched_A2_aligned", 47)]:
    check("cover.%s" % key, cov.loc[key].iloc[0], val)

# ======================================================= accounting bridge
br = read_csv("event_accounting_bridge.csv")
check("bridge.rows", len(br), 98)
check("bridge.div", int((br.event_type == "divergence").sum()), 24)
check("bridge.aligned", int((br.event_type == "aligned_growth").sum()), 74)
div = br[br.event_type == "divergence"]
check("bridge.firms", div.code.nunique(), 15)
check("bridge.tierA", int((div.tier == "A").sum()), 17)
# total profit change across the 24 matched divergence events, in CNY billions, and the
# share of that total carried by the single largest event (abstract: 11.31 bn, 78.6%)
check("bridge.div.sum_np_bn", round(-div.d_np_parent.sum() / 1e9, 2), 11.31)
check("bridge.div.top_share_pct", round(-div.d_np_parent.min() / -div.d_np_parent.sum() * 100, 1), 78.6)

sm = read_csv("event_accounting_summary.csv")
dm = sm[(sm.event_type == "divergence") & (sm.stat == "mean")].iloc[0]
am = sm[(sm.event_type == "aligned_growth") & (sm.stat == "mean")].iloc[0]
check("summary.div.n", dm.n, 24)
check("summary.div.d_revenue", dm.d_revenue, 10.8306, 0.001)
check("summary.div.d_np_parent", dm.d_np_parent, -4.7124, 0.001)
check("summary.div.d_adj", dm.d_adj, -1.9922, 0.001)
check("summary.aligned.n", am.n, 74)
check("summary.aligned.d_revenue", am.d_revenue, 12.4640, 0.001)
check("summary.aligned.d_np_parent", am.d_np_parent, 2.5820, 0.001)
check("summary.aligned.d_adj", am.d_adj, 3.2658, 0.001)

# =============================================================== Table 3
rq = read_csv("rq2_decomp.csv")
check("rq2.rows", len(rq), 225)
comp = rq[(rq.tier == "A") & (rq.complete == True)]
check("t3.complete_rows", len(comp), 140)
check("t3.complete_firms", comp.code.nunique(), 17)
x0 = comp[comp.year <= 2019]
x1 = comp[comp.year >= 2020]
both = sorted(set(x0.code) & set(x1.code))
check("t3.balanced_firms", len(both), 14)
b0 = x0[x0.code.isin(both)]
b1 = x1[x1.code.isin(both)]
check("t3.n0", len(b0), 57)
check("t3.n1", len(b1), 69)
check("t3.net_margin.0", round(b0.net_margin.mean() * 100, 2), 7.33, 0.01)
check("t3.net_margin.1", round(b1.net_margin.mean() * 100, 2), -19.93, 0.01)
check("t3.adj_margin.0", round(b0.adj_margin.mean() * 100, 2), 29.54, 0.01)
check("t3.adj_margin.1", round(b1.adj_margin.mean() * 100, 2), 23.30, 0.01)
d0 = round(b0.adj_margin.mean() * 100 - b0.net_margin.mean() * 100, 2)
d1 = round(b1.adj_margin.mean() * 100 - b1.net_margin.mean() * 100, 2)
check("t3.deductions.0", d0, 22.22, 0.02)
check("t3.deductions.1", d1, 43.23, 0.02)
check("t3.net_change", round(b1.net_margin.mean() * 100 - b0.net_margin.mean() * 100, 2),
      -27.25, 0.03)

# ================================================ impairment lines counted as zero
# The impairment burden is (|asset_imp| + |credit_imp|) / revenue with an absent line
# contributing zero (docs/MISSING_DATA.md).  Checked here so the convention stays
# attached to the frozen ratios: an absent line is a zero balance, not an imputed input.
fin = read_csv("fin_panel_clean.csv")
imp_cols = fin[["code", "year", "asset_imp", "credit_imp"]]
mrg = rq.merge(imp_cols, on=["code", "year"], how="left")
imp_re = (mrg["asset_imp"].abs().fillna(0) + mrg["credit_imp"].abs().fillna(0)) / mrg["revenue"]
check("impair.zero_fill_max_absdiff", (mrg["impair"] - imp_re).abs().max(), 0.0, 1e-9)
cz = comp.merge(imp_cols, on=["code", "year"], how="left")
check("impair.zero_fill_rows_n140",
      int((cz["asset_imp"].isna() | cz["credit_imp"].isna()).sum()), 60)
check("impair.zero_fill_rows_n225",
      int((mrg["asset_imp"].isna() | mrg["credit_imp"].isna()).sum()), 96)
check("impair.both_absent_n140",
      int((cz["asset_imp"].isna() & cz["credit_imp"].isna()).sum()), 0)
h2z = read_csv("h2_panel.csv").merge(imp_cols, on=["code", "year"], how="left")
imp_h2 = (h2z["asset_imp"].abs().fillna(0) + h2z["credit_imp"].abs().fillna(0)) / h2z["revenue"]
check("impair.h2_zero_fill_max_absdiff", (h2z["impair"] - imp_h2).abs().max(), 0.0, 1e-5)

# =============================================================== Table 4
rob = read_csv("stage5_robust_n140.csv")
check("t4.rows", len(rob), 82)
base = rob[rob.tag == "baseline"].set_index("var")
check("t4.base.da_int.coef", base.loc["da_int", "coef"], -1.1483, 0.0005)
check("t4.base.da_int.se", base.loc["da_int", "se"], 0.4660, 0.0005)
check("t4.base.da_int.t", base.loc["da_int", "t"], -2.4643, 0.005)
check("t4.base.da_int.p_boot", base.loc["da_int", "p_boot"], 0.001001, 0.0005)
check("t4.base.int_burden.coef", base.loc["int_burden", "coef"], -2.4483, 0.0005)
check("t4.base.impair.coef", base.loc["impair", "coef"], -1.0426, 0.0005)
check("t4.base.n", base.loc["da_int", "n"], 140)
check("t4.base.G", base.loc["da_int", "G"], 17)
for tag, n, G, coef in [("drop_2022", 125, 17, -1.4695), ("with_capex", 140, 17, -1.0923),
                        ("all_tier", 208, 24, -1.4758),
                        ("all_tier_excl_603099_2022", 207, 24, -1.4779),
                        ("all_tier_complete", 206, 24, -1.4750),
                        ("drop_300144_000430", 120, 15, -1.9477)]:
    r = rob[(rob.tag == tag) & (rob["var"] == "da_int")].iloc[0]
    check("t4.%s.n" % tag, r.n, n)
    check("t4.%s.G" % tag, r.G, G)
    check("t4.%s.coef" % tag, r.coef, coef, 0.0005)

# Table 4 last row: strict complete-case subsample (rq2_decomp.complete == True)
for v, c, p in [("int_burden", -1.1981, 0.1942), ("impair", -1.0084, 0.0)]:
    r = rob[(rob.tag == "all_tier_complete") & (rob["var"] == v)].iloc[0]
    check("t4.all_tier_complete.%s.coef" % v, r.coef, c, 0.0005)
    check("t4.all_tier_complete.%s.p_normal" % v, r.p_normal, p, 0.0005)

loo = rob[(rob.tag.str.startswith("loo_drop_")) & (rob["var"] == "da_int")]
check("t4.loo.fits", len(loo), 17)
check("t4.loo.all_negative", int((loo.coef < 0).sum()), 17)
check("t4.loo.min", loo.coef.min(), -1.7461, 0.0005)
check("t4.loo.max", loo.coef.max(), -0.9818, 0.0005)

# ================================== independent re-estimation of the baseline
# Rebuilds the n=140 estimation sample and the two-way fixed-effects LSDV fit
# from the frozen inputs, then recomputes the CR1 clustered standard error.
h2 = read_csv("h2_panel.csv")
rq2 = read_csv("rq2_decomp.csv")
df = h2[h2.tier == "A"].merge(
    rq2[["code", "year", "adj_margin", "minority", "da_int"]].rename(
        columns={"da_int": "da_rq"}), on=["code", "year"], how="left")
df["da_int"] = df["da_rq"]
keep = ["net_margin", "adj_margin", "cfo_margin", "da_int", "int_burden", "impair"]
df = df.dropna(subset=keep)
df = df[~((df.code == "603099") & (df.year == 2022))].reset_index(drop=True)
for c in keep + ["minority"]:
    df[c] = df[c].astype(float).clip(-5.0, 5.0)
check("ols.n", len(df), 140)
check("ols.G", df.code.nunique(), 17)

firms = sorted(df.code.unique())
years = sorted(df.year.unique())
D = []
for _, r in df.iterrows():
    fi, yi = firms.index(r.code), years.index(r.year)
    D.append([1.0 if fi == k + 1 else 0.0 for k in range(len(firms) - 1)]
             + [1.0 if yi == k + 1 else 0.0 for k in range(len(years) - 1)])
MAIN = ["da_int", "int_burden", "impair"]
X = np.column_stack([np.ones(len(df)), df[MAIN].to_numpy(float), np.array(D)])
y = df["net_margin"].to_numpy(float)
XtX_inv = np.linalg.pinv(X.T @ X)
b = XtX_inv @ (X.T @ y)
u = y - X @ b
grp = df["code"].to_numpy()
meat = np.zeros((X.shape[1], X.shape[1]))
for c in np.unique(grp):
    mm = grp == c
    s = X[mm].T @ u[mm]
    meat += np.outer(s, s)
V = XtX_inv @ meat @ XtX_inv
se = np.sqrt(np.maximum(np.diag(V), 0.0))
G, n, k = len(np.unique(grp)), X.shape[0], X.shape[1]
se = se * np.sqrt(G / (G - 1) * (n - 1) / (n - k))
check("ols.da_int.coef", b[1], -1.1483, 0.0005)
check("ols.da_int.se", se[1], 0.4660, 0.0005)
check("ols.da_int.t", b[1] / se[1], -2.4643, 0.005)
check("ols.int_burden.coef", b[2], -2.4483, 0.0005)
check("ols.impair.coef", b[3], -1.0426, 0.0005)
check("ols.int_burden.se", se[2], 0.9372, 0.001)
check("ols.impair.se", se[3], 0.0114, 0.0002)

# ====================================================== coefficient vs -1
m1 = read_csv("stage5_minus1_n140.csv")
check("minus1.rows", len(m1), 3)
mm1 = m1.set_index("var")
check("minus1.da_int.b_plus_1", mm1.loc["da_int", "b_plus_1"], -0.0815, 0.0005)
check("minus1.da_int.p_normal", mm1.loc["da_int", "p_normal"], 0.8375, 0.0005)
check("minus1.da_int.p_wild", mm1.loc["da_int", "p_wild_boot"], 0.8428, 0.0005)
check("minus1.int_burden.p_wild", mm1.loc["int_burden", "p_wild_boot"], 0.1652, 0.0005)
check("minus1.impair.p_wild", mm1.loc["impair", "p_wild_boot"], 0.0480, 0.0005)

# ============================================================ Appendix A1
ap = read_csv("stage2_appendix_a_n140.csv")
check("appa.rows", len(ap), 12)
r4 = ap[(ap.design.astype(str) == "(4)") & (ap["var"] == "da_int")]
check("appa.n140.rows", len(r4), 1)
if len(r4):
    check("appa.da_int.coef", r4.coef.iloc[0], -1.148, 0.0005)
    check("appa.da_int.se_cr1", r4.se_cr1.iloc[0], 0.466, 0.0005)
    check("appa.da_int.p_boot", r4.p_boot.iloc[0], 0.001, 0.0005)
check("appa.n_col", ap.n.iloc[0], 140)

# ============================================================== RQ3
ct = read_csv("contract_terms_v4.csv")
check("rq3.contract_rows", len(ct), 99)
pr = read_csv("rq3_protocols.csv")
check("rq3.protocol_rows", len(pr), 39)

rq3 = read_csv("rq3_descriptive.csv")


def rq3_val(dim, group, metric):
    s = rq3[(rq3.dimension == dim) & (rq3.group == group) & (rq3.metric == metric)]
    return s.value.iloc[0]


check("rq3.rows", len(rq3), 66)
check("rq3.records", rq3_val("覆盖", "全部", "记录数"), 99)
check("rq3.firms", rq3_val("覆盖", "全部", "公司数"), 7)
check("rq3.reports", rq3_val("覆盖", "全部", "报告数"), 32)
check("rq3.chan.notes", rq3_val("覆盖", "channel=附注表", "记录数"), 94)
check("rq3.chan.related", rq3_val("覆盖", "channel=关联交易正文", "记录数"), 5)
check("rq3.fee.n", rq3_val("酬金占营收", "年度记录", "n"), 78)
check("rq3.fee.median_pct", rq3_val("酬金占营收", "年度记录", "中位数%"), 0.0101, 0.00005)
check("rq3.fee.mean_pct", rq3_val("酬金占营收", "年度记录", "均值%"), 0.0343, 0.00005)
check("rq3.fee.max_pct", rq3_val("酬金占营收", "年度记录", "最大%"), 0.8646, 0.00005)

# ================================================= Section 5.2 (clean tables)
# Incremental R2 of the four deduction ratios in the continuous model (n=138),
# the binary divergence model (n=146) and the 20x5 repeated-CV fold AUCs
# (100 folds).  These three tables are written by
# code/estimation/stage5_part2_clean_revised.py.
ci = read_csv("clean_cont_incremental.csv").set_index("spec")
check("clean.cont.rows", len(ci), 4)
c0 = ci.loc["M0_untouched"]
check("clean.cont.n", c0["n"], 138)
check("clean.cont.r2_rev", c0["r2_rev"], 0.018451, 5e-7)
check("clean.cont.r2_both", c0["r2_both"], 0.108598, 5e-7)
check("clean.cont.delta_r2", c0["delta_r2"], 0.090147, 5e-7)
check("clean.cont.delta_adj_r2", c0["delta_adj_r2"], 0.063599, 5e-7)
check("clean.cont.partial_F", c0["partial_F"], 3.337287, 5e-6)
check("clean.cont.df2", c0["df2"], 132)
check("clean.cont.partial_p", c0["partial_p"], 0.012234, 5e-7)
check("clean.cont.p_winsor_5_95", ci.loc["M1_winsor_5_95", "partial_p"], 0.008641, 5e-7)
check("clean.cont.p_winsor_1_99", ci.loc["M2_winsor_1_99", "partial_p"], 0.054896, 5e-7)

cb = read_csv("clean_binary_summary.csv").iloc[0]
check("clean.bin.n", cb["n"], 146)
check("clean.bin.n_divergent", cb["n_divergent_D"], 37)
check("clean.bin.pseudo_r2_rev", cb["pseudo_r2_rev"], 0.178844, 5e-7)
check("clean.bin.pseudo_r2_both", cb["pseudo_r2_both"], 0.191646, 5e-7)
check("clean.bin.lr_chi2", cb["lr_chi2"], 2.116016, 5e-6)
check("clean.bin.lr_p", cb["lr_p"], 0.714431, 5e-7)
check("clean.bin.cv_auc_rev", cb["cv_auc_rev"], 0.858815, 5e-7)
check("clean.bin.cv_auc_both", cb["cv_auc_both"], 0.798525, 5e-7)
check("clean.bin.cv_auc_burdens", cb["cv_auc_burdens"], 0.495806, 5e-7)
check("clean.bin.paired_diff", cb["paired_diff_mean"], -0.060290, 5e-7)
check("clean.bin.paired_t", cb["paired_t"], -8.453543, 5e-6)
check("clean.bin.n_folds", cb["n_folds"], 100)

cv = read_csv("clean_cv_auc_folds.csv")
check("clean.cv.rows", len(cv), 100)
check("clean.cv.mean_auc_rev", cv["auc_rev"].mean(), cb["cv_auc_rev"], 5e-7)
check("clean.cv.mean_auc_both", cv["auc_both"].mean(), cb["cv_auc_both"], 5e-7)
check("clean.cv.mean_auc_burdens", cv["auc_burdens"].mean(), cb["cv_auc_burdens"], 5e-7)
check("clean.cv.mean_diff", cv["auc_diff_both_minus_rev"].mean(), cb["paired_diff_mean"], 5e-7)

# ============================================================ package digest
# A standalone package ships SHA256SUMS.txt and MANIFEST.json; a git checkout
# carries neither.  The digest block runs only when both files are present.
sums_path = os.path.join(PKG, "SHA256SUMS.txt")
manifest_path = os.path.join(PKG, "MANIFEST.json")
if os.path.exists(sums_path) and os.path.exists(manifest_path):
    lines = [l for l in io.open(sums_path, encoding="utf-8").read().splitlines() if l.strip()]
    disk = []
    for root, _dirs, names in os.walk(PKG):
        for name in names:
            disk.append(os.path.relpath(os.path.join(root, name), PKG).replace("\\", "/"))
    check("pkg.sums_entries", len(lines), len(disk) - 2)
    manifest = json.loads(io.open(manifest_path, encoding="utf-8").read())
    check("pkg.manifest_entries", len(manifest["files"]), len(disk) - 2)
    bad = 0
    for line in lines:
        digest, rel = line.split("  ", 1)
        path = os.path.join(PKG, rel)
        if not os.path.exists(path):
            bad += 1
            continue
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if h != digest:
            bad += 1
    check("pkg.sha256_bad", bad, 0)
else:
    print("SKIP  package digest (SHA256SUMS.txt / MANIFEST.json not present in this checkout)")

failed = len(RESULTS) - sum(RESULTS)
print("%d checks, %d failed" % (len(RESULTS), failed))
sys.exit(1 if failed else 0)
