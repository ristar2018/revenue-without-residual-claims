# revenue-without-residual-claims

Replication package for the study reported in *The Negative-Base Measurement Trap:
Reclassifying the Tourism Revenue–Profit Conversion Gap in China*.

The paper asks how often revenue rises while profit attributable to the parent falls in
China's listed tourism firms, whose operating rights are defined by concession and
entrusted-management contracts. Its first contribution is a measurement one: because the
growth rate of profit is computed against a base that is negative in a large minority of
firm-years, the sign of that growth rate is not the sign of the monetary change. The paper
shows that the growth-rate rule and the monetary-change rule disagree on 42 of 240 adjacent
year comparisons, that all 42 disagreements arise where prior-year profit is negative, and
that the growth-rate rule both manufactures divergences (35) and masks genuine ones (7). It
then adopts a monetary-first rule and decomposes the resulting gap into the accounting lines
that absorb it — non-controlling interests, interest burden, asset and credit impairment,
and depreciation and amortisation. Three questions run through the paper: how large the
divergence is once the sign convention is fixed (RQ1), which lines carry it (RQ2), and what
the fee clauses of the underlying contracts look like (RQ3).

This repository holds the derived data, the coding documentation, the analysis scripts and
a verification script. The manuscript sources, the typeset PDF and the figures are not
deposited here.

Repository: <https://github.com/ristar2018/revenue-without-residual-claims>.
Citation metadata is in `CITATION.cff`.

**Version.** This deposit is the v3 release (2026-12-25). It replaces the earlier v2 and
v1.6 releases; v1.6 is archived at tag `v1.6`. See [Version history](#version-history) for
what changed and which files are leftovers from earlier versions.

## Headline numbers

| Item | Value |
|---|---|
| Listed firms / firm-years | 24 / 264 (2015–2025) |
| Firm-years with calculable growth | 240 |
| Revenue up, profit down — monetary-change rule (headline) | 40 of 240 (16.7%) |
| Same, Tier A operators (17 firms) | 27 of 170 (15.9%) |
| Same, Tier B / Tier C operators | 7 of 40 (17.5%) / 6 of 30 (20.0%) |
| Revenue up, profit down — growth-rate rule (companion) | 68 of 240 (28.3%) |
| Same, Tier A | 45 of 170 (26.5%) |
| Comparisons where the two rules disagree | 42 of 240 (17.5%): 35 false, 7 masked |
| Discordance rate among negative-base transitions | 62.7% (42 of 67); Tier A 69.8% (30 of 43) |
| Correlation of revenue and profit: levels / growth rates | 0.198 / 0.118 |
| Firm-year statements screened (2015–2024) | 226 |
| Firm-years with all five decomposition items | 206 |
| Divergence events matched to a full accounting bridge | 98 (24 divergence, 74 aligned growth) |
| Aggregate profit change across the 24 divergence events | CNY −11.31 billion (15 firms) |
| Share of that change from one event (000069, 2021) | 78.6% |
| Impairment share of the aggregate change, incl. / excl. that event | 36.0% / 79.3% |
| Period bridge, parent-attributable margin 2015–2019 → 2020–2024 | 7.33% → −19.93% (−27.25 pp) |
| Same, revenue-weighted pooled ratio | 15.72% → −4.90% (−20.62 pp) |
| Same, median of the 14 firm-period means | 8.80% → −5.35% (−14.14 pp) |
| Firms whose mean margin fell (of 14 comparable) | 11 of 14 |
| Estimation sample, deduction-line model | 140 firm-years (17 firms) |
| Incremental R² of the four deduction ratios (continuous model) | n = 138, ΔR² = 0.090 (partial F = 3.34, p = .012) |
| Repeated-CV AUC: revenue / revenue + deductions / deductions only | 0.859 / 0.799 / 0.496 (100 folds; paired difference −0.060) |
| Fee records coded from annual reports | 99 (7 firms, 32 reports) |
| Agreement-level protocol records | 39 |

## What is here

```
data/              51 CSV files: panels, stage-0 ledgers, result tables, audit records
code/              measurement, parsing, cleaning and descriptive scripts
code/estimation/   archived estimation scripts (they write over data/ when run)
checks/            verify_numbers_v2.py: independent recomputation of the reported numbers
docs/              coding manual, clause inventory, screening log, robustness, missing data
environment.md     interpreter and library versions of the frozen outputs
CITATION.cff       citation metadata
```

`checks/verify_numbers_v2.py` imports no other script: it recomputes each reported quantity
from the CSVs and compares it with the frozen value — 223 checks covering the Table 1
classification and its sensitivity panels, the sample flow, event matching, the accounting
bridge, Table 3, Table 4 and its leave-one-out fits, a from-scratch re-fit of the two-way
fixed-effects model with a hand-computed CR1 standard error, the coefficient-versus-−1
tests, Appendix Table A1, the Section 5.2 clean re-estimation (incremental R², the binary
divergence model and the 100 repeated-CV folds), and the RQ3 descriptives.

`code/estimation/` holds the eight scripts that produced the frozen estimation files. They
**overwrite** the files in `data/` and drop a short log in `audit/` (git-ignored), so copy the
repository first if you want to re-run them. Each locates the repository root by walking up
to the folder that contains `data/`; `stage5_part2_clean_revised.py` is the exception, it
takes the data directory as its only argument and writes only there.

The underlying annual reports are public filings distributed by CNINFO . They are
not redistributed here; `code/collect_w1.py` retrieves them from the public endpoint and
`data/pdf_manifest.csv` records the exact documents used. The year-by-year coding of the
contract clauses and of the statement items is documented in `docs/`.

## Reproducing the results

Python 3.14.6 with pandas, numpy, scipy, statsmodels, scikit-learn and matplotlib; see
`environment.md` for the exact versions. No network access is needed. Run from the
repository root; every script locates `data/` on its own.

```
python checks/verify_numbers_v2.py     # read-only: 223 numeric checks on data/
python code/rq1_stats.py               # divergence counts under both rules -> data/rq1_stats.csv
python code/rq3_stats.py               # contract descriptives -> data/rq3_*.csv
python code/build_clean.py             # rebuild data/fin_panel_clean.csv from fin_panel.csv + stage-0 ledgers
cd code/estimation
python rq2_decomp.py                   # rebuild the decomposition and the rq2_* summary tables
python stage1_event_bridge.py          # event matching and the accounting bridge
python stage2_final_n140.py            # re-estimation at n = 140 (Appendix Table A1)
python stage2_supplement.py            # sensitivity, coefficient-versus-−1 tests, construction audit
python stage5_robust_n140.py           # Table 4 robustness grid (999 wild-bootstrap draws per coefficient)
python stage5_part2_clean_revised.py <data_dir>   # Section 5.2 clean re-estimation; writes only to <data_dir>
python h2_op_layer.py                  # operating-layer margin specifications
python h2_robust.py                    # inference references for the main model
```

`checks/verify_numbers_v2.py -v` lists every individual check. The scripts in `code/`
reproduce their CSV outputs column by column on the same inputs. The scripts in
`code/estimation/` reproduce the frozen estimation files column by column as well, with one
known intermediate: `stage2_supplement.py` also writes `stage2_appendix_a.csv` (n = 141,
before the 603099/2022 exclusion) that is not part of the deposit. `stage5_part2_clean_revised.py`
is deterministic (fixed seed 20261112 for the 20 × 5 repeated stratified folds), but it reads
the data directory you hand it and writes there, so point it at a copy.

`h2_op_layer.py` and `h2_robust.py` do not apply the 603099/2022 exclusion, so they
regenerate the n = 141 files `h2_op_layer.csv` and `h2_robust.csv`; `stage2_supplement.py`
likewise writes `stage2_coef_vs_minus1.csv` at n = 141. The n = 140 counterparts of those
tests are `stage2_appendix_a_n140.csv` (coefficients with the four reference distributions),
`stage5_robust_n140.csv` and `stage5_minus1_n140.csv`.

Collection and parsing (`collect_w1.py`, `dump_text.sh`, `parse_fin.py`, `parse_cashflow.py`,
`extract_mgmt.py`, `finalize_contract4.py`) need network access to CNINFO and the PDF text
dumps; they document how the derived files were produced rather than being needed to
reproduce the estimates.

## Conventions

* Sample: 24 A-share listed tourism firms, 2015–2025, 264 firm-years; the first year of each
  firm has no calculable change, leaving 240 adjacent-year comparisons.
* Divergence: revenue up and parent-attributable net profit down. The headline rule is
  monetary-first: D = 1(ΔRevenue > 0, ΔNP < 0) on the reported amounts, which is invariant to
  the sign of the base-year profit. The growth-rate rule, which compares the percentage
  changes computed from levels (not the vendor growth field), is reported alongside as the
  companion classification; the 42 comparisons on which the two disagree are all negative-base
  transitions and are tabulated in Table 1, Panel C.
* Decomposition identity: adjusted margin = net margin + minority interests + interest
  burden + impairment + D&A, verified to 1e-9 (largest absolute residual 4.4e-16 over the
  206 firm-years with all five items).
* Estimation sample: Tier A operators, complete cases, winsorised at ±5; n = 140, G = 17
  firms (603099/2022 excluded, parent net profit missing). The Section 5.2 clean
  re-estimation uses the same panel with n = 138 for the continuous margin model and
  n = 146 for the binary divergence model, its own complete-case rule stated in
  `docs/ROBUSTNESS.md`.
* Inference: two-way (firm and year) fixed effects, standard errors clustered by firm with
  the CR1 small-sample correction, t reference distribution with G − 1 = 16 degrees of
  freedom, wild cluster bootstrap with 999 replications and the null imposed, seed 20261112.
  The cross-validated AUCs use 20 repeats of stratified 5-fold cross-validation (100 folds),
  same seed.
* No imputation: missing items are left missing and the affected firm-years are dropped, with
  the resulting sample flow reported in `data/h2_sample_flow.csv` and `docs/MISSING_DATA.md`.
  One convention sits beside that rule: the impairment burden adds `asset_imp` and `credit_imp`
  in absolute value and an absent line counts as zero (an absent `credit_imp` is mostly the
  pre-2019 line that did not exist yet, an absent `asset_imp` mostly a zero balance). It is
  spelled out in `docs/MISSING_DATA.md` and checked by `checks/verify_numbers_v2.py`.

## Data files

`data/` holds 51 CSV files. `data/CODEBOOK.md` is the full inventory: every file, its row
count, its columns and the script that writes it. The main ones:

| File | Rows | Content |
|---|---:|---|
| `panel_annual_2015_2025_v2.csv` | 264 | Firm-year panel 2015–2025: revenue, parent net profit, ROE, growth fields, tier, source flags |
| `fin_panel.csv` | 226 | Statement items as parsed from the notes tables, before adjudication |
| `fin_panel_clean.csv` | 226 | Cleaned statement-level panel (40 columns) used to build the decomposition |
| `stage0_revenue_audit.csv` | 226 | Stage-0 revenue adjudication: PDF value, source, status, clean value |
| `stage0_numerator_ledger.csv` | 1130 | Stage-0 per-cell adjudication of the five decomposition items (226 × 5) |
| `depreciation_verified_base.csv` | 226 | Verified fixed-asset depreciation reconciled against the fixed-asset roll-forward (basis of `da_int`) |
| `rq2_decomp.csv` | 225 | Accounting decomposition: margins, minority, interest, impairment, D&A, identity residual, completeness flag |
| `rq2_summary.csv`, `rq2_by_firm.csv`, `rq2_loss_years.csv` | 11 / 17 / 67 | RQ2 aggregates rebuilt from the current decomposition: tier summary, firm means, loss-year detail |
| `h2_panel.csv` | 226 | Explanatory variables (D&A intensity, interest burden, debt stock, asset structure, turnover, impairment, capex intensity) |
| `rq1_stats.csv` | 4 | Tier-level and pooled summary of the divergence classification |
| `level_sign.csv` | 8 | Monetary-rule classification and its cross-tabulation with the growth-rate one |
| `stage2_rq1_sensitivity.csv` | 12 | Window / data-source sensitivity of the classification |
| `h2_sample_flow.csv` | 6 | Sample construction steps S0–S5 with counts and rules |
| `event_match_coverage.csv`, `event_unmatched_reasons.csv` | 8 / 8 | Event-matching funnel and the reasons pairs drop out |
| `divergence_event_match.csv` | 200 | Consecutive-year pairs with match status |
| `event_accounting_bridge.csv`, `event_accounting_summary.csv` | 98 / 4 | Matched events: changes in revenue, profit and each deduction; means and medians |
| `stage5_robust_n140.csv` | 82 | Table 4 robustness grid (baseline, leave-one-out, periods, subsamples, pooled) |
| `stage5_minus1_n140.csv` | 3 | Test of each burden coefficient against −1 |
| `stage5_incremental_n140.csv` | 3 | Incremental explanatory content (R², pseudo-R², cross-validated AUC) |
| `clean_cont_incremental.csv` | 4 | Section 5.2 incremental R² of the four deduction ratios (untouched, 5–95, 1–99 winsorised) |
| `clean_binary_summary.csv` | 1 | Section 5.2 binary divergence model: pseudo-R², LR test, CV AUCs, paired fold difference |
| `clean_cv_auc_folds.csv` | 100 | Per-fold AUCs behind the paired difference (20 × 5 repeated stratified CV) |
| `stage2_appendix_a_n140.csv` | 12 | Appendix Table A1 (single-burden, joint, alternative dependent variables) |
| `stage2_excl_603099.csv`, `stage2_construction_audit.csv` | 3 / 22 | Sensitivity to excluding 603099; construction audit of the burden variables |
| `contract_terms_v4.csv` | 99 | Fee records extracted from 32 reports (contract terms, scope, amount, channel) |
| `contract_protocols.csv`, `rq3_protocols.csv` | 39 / 39 | Protocol-level aggregation of the fee records; protocol list used in the RQ3 descriptives |
| `rq3_descriptive.csv` | 66 | RQ3 descriptives: coverage, fees, fee-to-revenue ratios, case detail |
| `miss_typology.csv`, `miss_rowclass.csv`, `fin_miss.csv` | 28 / 225 / 225 | Missing-data typology and the matrix behind it |
| `cashflow_panel.csv`, `fin_vs_em.csv` | 311 / 120 | Cash-flow items; cross-check of parsed items against a vendor database |
| `pdf_manifest.csv`, `stats_manifest.csv`, `mgmt_summary.csv` | 325 / 12 / 120 | Retrieval and screening record |

`docs/` describes the data: `CODING_MANUAL.md` (every categorical value), `CLAUSE_INVENTORY.md`
(the contract clauses), `SCREENING_LOG.md` (document retrieval), `MISSING_DATA.md` (the
missing-data typology), `ROBUSTNESS.md` (Table 4 and the boundary tests).

## Version history

**v3 (2026-12-25).** The paper was reframed around the negative-base measurement trap: the
monetary-change rule became the headline classification and the growth-rate rule the
companion, with the cross-classification of the two (42 discordant comparisons, 35 false and
7 masked divergences, all with a negative base) reported as a result rather than a
robustness note. The estimation files were extended: `stage5_robust_n140.csv` grew to 82
rows, and Section 5.2 now reports a clean re-estimation written by the new
`code/estimation/stage5_part2_clean_revised.py` (`clean_cont_incremental.csv`,
`clean_binary_summary.csv`, `clean_cv_auc_folds.csv`). `code/estimation/rq2_decomp.py` was
added and the three `rq2_*` aggregate files were regenerated from the current decomposition;
`depreciation_verified_base.csv` was added as the documented basis of `da_int`. The
verification script now runs 223 checks. `CITATION.cff` was updated to version 3.0 and the
new title.

**v2 (2026-12-21).** Sample and estimation moved to n = 140, G = 17 (603099/2022 excluded
because parent net profit is missing); the revenue field and the five decomposition items
were re-adjudicated against the annual reports (stage 0, ledgers `stage0_revenue_audit.csv`
and `stage0_numerator_ledger.csv`); the event matching and the accounting bridge were
rebuilt; `docs/ROBUSTNESS.md` and `docs/MISSING_DATA.md` were rewritten on the new numbers;
the v1.6 estimation and figure scripts were withdrawn (`build_h2.py`, `incremental_r2.py`,
`miss_typology.py`, `overlap_check.py`, `figs.py`, `figs_en.py`) and replaced by
`code/estimation/`.

Files kept from v1.6 because the deposit is additive: the CSVs that only v1.6 produced
(`fin_panel.csv`, `fin_vs_em.csv`, `fin_miss.csv`, `cashflow_panel.csv`,
`contract_amount_check.csv`, `contract_table_totals.csv`, `contract_fee_panel.csv`,
`mgmt_summary.csv`, `overlap_check.csv`, `pdf_manifest.csv`, `stats_manifest.csv`,
`miss_typology.csv`, `miss_rowclass.csv`, `h2_miss_sensitivity.csv`) and five intermediate
result files from the n = 141 sample: `h2_results.csv`, `h2_op_layer.csv`, `h2_robust.csv`,
`stage2_coef_vs_minus1.csv`, `incremental_r2.csv`. These five are superseded by the n = 140
files and are cited nowhere in the manuscript. They are not dead weight: `h2_op_layer.py`
and `h2_robust.py` do not apply the 603099/2022 exclusion, so re-running them reproduces
`h2_op_layer.csv` and `h2_robust.csv` at n = 141 (`h2_op_layer.py` also reads
`h2_results.csv` as its cross-check reference, so that file must stay in `data/`), and
`stage2_supplement.py` writes `stage2_coef_vs_minus1.csv` at n = 141; `incremental_r2.csv`
has no writer in this deposit. `h2_miss_sensitivity.csv` belongs to the v1.6 zero-fill
sensitivity, which v2 dropped (no imputation).

**v1.6.** Earlier deposit, archived at tag `v1.6`
(`git checkout v1.6 -- .` restores that state, `git show v1.6:README.md` its readme).

## License

Code: MIT (`LICENSE`). Data and documentation: CC BY 4.0 (`LICENSE-DATA`).
