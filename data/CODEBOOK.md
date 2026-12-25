# Codebook

Inventory of the 51 CSV files in `data/`. Each block gives the shape of the file, the
script that writes it, whether it is part of the current (v3) analysis, and the type and
number of missing values of every column. `docs/CODING_MANUAL.md` defines the categorical
values, `docs/MISSING_DATA.md` the missing-data typology.

All files are UTF-8 with a byte-order mark, comma separated, with a header row. Monetary
values are in yuan unless the column name says otherwise. `code` is the six-digit exchange
code, `year` the reporting year. `tier` classifies operating scope: A = the firm operates
the scenic area directly, B = partial or indirect operating exposure, C = travel services
without direct scenic operation.

Status: **current** = used by the v3 analysis or documentation; **v1.6 leftover** = produced
only by the earlier deposit and kept for the record, read by no current script; **n = 141
sample** = written or read by a script in this deposit that does not apply the 603099/2022
exclusion (`h2_op_layer.py`, `h2_robust.py`, `stage2_supplement.py`), superseded by the
n = 140 files and cited nowhere in the manuscript; **retired** = an earlier sample version
with no writer in this deposit.

## Index

| File | Rows | Columns | Status | Writer |
|---|---:|---:|---|---|
| `cashflow_panel.csv` | 311 | 12 | v1.6 leftover | code/parse_cashflow.py |
| `clean_binary_summary.csv` | 1 | 19 | current | code/estimation/stage5_part2_clean_revised.py |
| `clean_cont_incremental.csv` | 4 | 11 | current | code/estimation/stage5_part2_clean_revised.py |
| `clean_cv_auc_folds.csv` | 100 | 5 | current | code/estimation/stage5_part2_clean_revised.py |
| `contract_amount_check.csv` | 40 | 9 | v1.6 leftover | not deposited (`tools/check_amounts.py` in the working tree) |
| `contract_fee_panel.csv` | 45 | 6 | v1.6 leftover | code/contract_summary.py |
| `contract_protocols.csv` | 39 | 11 | current | code/contract_summary.py |
| `contract_table_totals.csv` | 31 | 8 | v1.6 leftover | not deposited (`tools/table_bbox6.py` in the working tree) |
| `contract_terms_v4.csv` | 99 | 18 | current | code/finalize_contract4.py (with code/add_text_contracts.py, code/patch_pricing_notes_20261125.py) |
| `depreciation_verified_base.csv` | 226 | 25 | current | not deposited (working-tree reconciliation script); read by code/estimation/rq2_decomp.py |
| `divergence_event_match.csv` | 200 | 22 | current | code/estimation/stage1_event_bridge.py |
| `event_accounting_bridge.csv` | 98 | 22 | current | code/estimation/stage1_event_bridge.py |
| `event_accounting_summary.csv` | 4 | 15 | current | code/estimation/stage1_event_bridge.py |
| `event_match_coverage.csv` | 8 | 3 | current | code/estimation/stage1_event_bridge.py |
| `event_unmatched_reasons.csv` | 8 | 3 | current | code/estimation/stage1_event_bridge.py |
| `fin_miss.csv` | 225 | 4 | v1.6 leftover | code/parse_fin.py |
| `fin_panel.csv` | 226 | 31 | v1.6 leftover | code/parse_fin.py |
| `fin_panel_clean.csv` | 226 | 40 | current | code/build_clean.py |
| `fin_vs_em.csv` | 120 | 8 | v1.6 leftover | code/verify_fin.py |
| `h2_miss_sensitivity.csv` | 2 | 13 | v1.6 leftover | not deposited (`tools/miss_typology.py` in the working tree) |
| `h2_op_layer.csv` | 18 | 16 | n = 141 sample | code/estimation/h2_op_layer.py |
| `h2_panel.csv` | 226 | 16 | current | not deposited (`tools/build_h2.py` in the working tree); read by code/estimation/stage2_supplement.py and stage5_robust_n140.py |
| `h2_results.csv` | 37 | 9 | n = 141 sample | not deposited (no writer in this deposit); read as the cross-check reference by code/estimation/h2_op_layer.py |
| `h2_robust.csv` | 31 | 8 | n = 141 sample | code/estimation/h2_robust.py |
| `h2_sample_flow.csv` | 6 | 5 | current | not deposited (`tools/miss_typology.py` in the working tree) |
| `incremental_r2.csv` | 6 | 24 | retired | not deposited (written by the withdrawn v1.6 `incremental_r2.py`); no writer in this deposit |
| `level_sign.csv` | 8 | 8 | current | not deposited (`tools/level_sign.py` in the working tree) |
| `mgmt_summary.csv` | 120 | 6 | v1.6 leftover | code/parse_mgmt.py (with code/extract_mgmt.py) |
| `miss_rowclass.csv` | 225 | 5 | current | not deposited (`tools/miss_typology.py` in the working tree) |
| `miss_typology.csv` | 28 | 7 | current | not deposited (`tools/miss_typology.py` in the working tree) |
| `overlap_check.csv` | 19 | 4 | v1.6 leftover | not deposited (`tools/overlap_check.py` in the working tree) |
| `panel_annual_2015_2025_v2.csv` | 264 | 13 | current | code/build_panel2.py |
| `pdf_manifest.csv` | 325 | 15 | v1.6 leftover | code/collect_w1.py |
| `rq1_stats.csv` | 4 | 12 | current | code/rq1_stats.py |
| `rq2_by_firm.csv` | 17 | 9 | current | code/estimation/rq2_decomp.py |
| `rq2_decomp.csv` | 225 | 13 | current | code/estimation/rq2_decomp.py; read and checked by code/estimation/stage2_supplement.py |
| `rq2_loss_years.csv` | 67 | 14 | current | code/estimation/rq2_decomp.py |
| `rq2_summary.csv` | 11 | 9 | current | code/estimation/rq2_decomp.py |
| `rq3_descriptive.csv` | 66 | 4 | current | code/rq3_stats.py |
| `rq3_protocols.csv` | 39 | 9 | current | code/rq3_stats.py |
| `stage0_numerator_ledger.csv` | 1130 | 11 | current | not deposited (`tools/make_numerator_ledger.py` in the working tree); read by code/build_clean.py |
| `stage0_revenue_audit.csv` | 226 | 14 | current | not deposited (stage-0 revenue audit script in the working tree); read by code/build_clean.py |
| `stage2_appendix_a_n140.csv` | 12 | 16 | current | code/estimation/stage2_final_n140.py |
| `stage2_coef_vs_minus1.csv` | 3 | 10 | n = 141 sample | code/estimation/stage2_supplement.py |
| `stage2_construction_audit.csv` | 22 | 2 | current | code/estimation/stage2_supplement.py |
| `stage2_excl_603099.csv` | 3 | 13 | current | code/estimation/stage2_supplement.py |
| `stage2_rq1_sensitivity.csv` | 12 | 6 | current | code/estimation/stage2_supplement.py |
| `stage5_incremental_n140.csv` | 3 | 19 | current | code/estimation/stage5_robust_n140.py |
| `stage5_minus1_n140.csv` | 3 | 10 | current | not deposited (regenerated during an earlier revision; no writer in this deposit) |
| `stage5_robust_n140.csv` | 82 | 10 | current | code/estimation/stage5_robust_n140.py |
| `stats_manifest.csv` | 12 | 11 | v1.6 leftover | not deposited (`tools/collect_stats.py` in the working tree) |

## `cashflow_panel.csv`

Cash-flow statement and supplementary-disclosure items per firm-year: operating cash flow, capital expenditure, depreciation and amortisation taken from the cash-flow statement, and disposals of fixed assets. Used in v1.6 as an alternative source for D&A; kept for the record.

Rows: 311. Columns: 12. Status: v1.6 leftover. Writer: code/parse_cashflow.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `kind` | str | 0 |
| `cfo` | float64 | 1 |
| `src_cfo` | str | 1 |
| `capex` | float64 | 2 |
| `src_capex` | str | 2 |
| `dep_fa` | float64 | 1 |
| `src_dep_fa` | str | 1 |
| `am_ia_cf` | float64 | 1 |
| `am_lt_cf` | float64 | 3 |
| `disp_fa` | float64 | 182 |

## `clean_binary_summary.csv`

Section 5.2 clean re-estimation, binary divergence model: one row with the sample size, the number of divergent firm-years, the pseudo R-squared of the three logit specifications, the likelihood-ratio test, the cross-validated AUCs (revenue only, both, burdens only) and the paired per-fold difference (mean, 95% CI, t, p over 100 folds).

Rows: 1. Columns: 19. Status: current. Writer: code/estimation/stage5_part2_clean_revised.py.

| Column | Type | Missing |
|---|---|---:|
| `n` | int64 | 0 |
| `n_divergent_D` | int64 | 0 |
| `base_rate` | float64 | 0 |
| `pseudo_r2_rev` | float64 | 0 |
| `pseudo_r2_both` | float64 | 0 |
| `pseudo_r2_burdens_only` | float64 | 0 |
| `lr_chi2` | float64 | 0 |
| `lr_df` | int64 | 0 |
| `lr_p` | float64 | 0 |
| `cv_auc_rev` | float64 | 0 |
| `cv_auc_both` | float64 | 0 |
| `cv_auc_burdens` | float64 | 0 |
| `paired_diff_mean` | float64 | 0 |
| `paired_diff_ci95_lo` | float64 | 0 |
| `paired_diff_ci95_hi` | float64 | 0 |
| `paired_t_df` | int64 | 0 |
| `paired_t` | float64 | 0 |
| `paired_p` | float64 | 0 |
| `n_folds` | int64 | 0 |

## `clean_cont_incremental.csv`

Section 5.2 clean re-estimation, continuous model: OLS of the adjusted margin on revenue growth alone, on the four deduction ratios alone and on both, under three winsorisation choices (untouched, 5-95, 1-99), with R-squared, adjusted R-squared, incremental delta R-squared, the partial F statistic and its p value.

Rows: 4. Columns: 11. Status: current. Writer: code/estimation/stage5_part2_clean_revised.py.

| Column | Type | Missing |
|---|---|---:|
| `spec` | str | 0 |
| `n` | int64 | 0 |
| `r2_rev` | float64 | 0 |
| `r2_both` | float64 | 0 |
| `r2_burdens_only` | float64 | 0 |
| `delta_r2` | float64 | 0 |
| `delta_adj_r2` | float64 | 0 |
| `partial_F` | float64 | 0 |
| `df1` | int64 | 0 |
| `df2` | float64 | 0 |
| `partial_p` | float64 | 0 |

## `clean_cv_auc_folds.csv`

Per-fold AUCs behind the paired difference in `clean_binary_summary.csv`: 20 repeats of stratified 5-fold cross-validation (100 folds, seed 20261112), AUC of the revenue-only, both and burdens-only models and the fold difference between the first two.

Rows: 100. Columns: 5. Status: current. Writer: code/estimation/stage5_part2_clean_revised.py.

| Column | Type | Missing |
|---|---|---:|
| `fold` | int64 | 0 |
| `auc_rev` | float64 | 0 |
| `auc_both` | float64 | 0 |
| `auc_burdens` | float64 | 0 |
| `auc_diff_both_minus_rev` | float64 | 0 |

## `contract_amount_check.csv`

Reconciliation of the fee amount read from each annual-report table: number of records, number with a parsed amount, sum of the records against the printed total, and a match flag.

Rows: 40. Columns: 9. Status: v1.6 leftover. Writer: not deposited (`tools/check_amounts.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `kind` | str | 0 |
| `page` | int64 | 0 |
| `n_rec` | int64 | 0 |
| `n_amt` | int64 | 0 |
| `sum_amount` | float64 | 0 |
| `sum_printed` | float64 | 23 |
| `match` | str | 23 |

## `contract_fee_panel.csv`

Fee total per firm-year-kind, with the number of protocols it covers.

Rows: 45. Columns: 6. Status: v1.6 leftover. Writer: code/contract_summary.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `kind` | str | 0 |
| `nature` | str | 0 |
| `fee_total_yuan` | float64 | 0 |
| `n_protocols` | int64 | 0 |

## `contract_protocols.csv`

Protocol-level aggregation of the fee records: one row per concession or entrusted-management protocol, with counterparty, scope, nature, dates, number of annual reports, fee series and mean fee.

Rows: 39. Columns: 11. Status: current. Writer: code/contract_summary.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `counterparty` | str | 0 |
| `scope` | str | 0 |
| `nature` | str | 0 |
| `start_date` | str | 0 |
| `end_date` | str | 14 |
| `n_reports` | int64 | 0 |
| `first_report` | str | 0 |
| `last_report` | str | 0 |
| `fee_series` | str | 0 |
| `fee_mean` | float64 | 0 |

## `contract_table_totals.csv`

Printed table totals against the sum of the parsed records, per table and page.

Rows: 31. Columns: 8. Status: v1.6 leftover. Writer: not deposited (`tools/table_bbox6.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `kind` | str | 0 |
| `page` | int64 | 0 |
| `n_rec` | int64 | 0 |
| `sum_rec` | float64 | 0 |
| `printed_total` | float64 | 18 |
| `match` | str | 18 |

## `contract_terms_v4.csv`

The fee records themselves: one row per fee record found in the 32 annual reports, with counterparty, operator, scope (raw and coded), contract dates, pricing clause, amount in yuan, nature, channel and a parse flag.

Rows: 99. Columns: 18. Status: current. Writer: code/finalize_contract4.py (with code/add_text_contracts.py, code/patch_pricing_notes_20261125.py).

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `kind` | str | 0 |
| `page` | int64 | 0 |
| `rec` | int64 | 0 |
| `counterparty` | str | 0 |
| `operator` | str | 0 |
| `scope` | str | 0 |
| `scope_raw` | str | 5 |
| `start_date` | str | 0 |
| `end_date` | str | 41 |
| `pricing` | str | 0 |
| `amount_yuan` | float64 | 0 |
| `nature` | str | 0 |
| `note` | str | 54 |
| `parse_flag` | str | 0 |
| `channel` | str | 0 |
| `pct_same_type` | float64 | 94 |

## `depreciation_verified_base.csv`

Verified fixed-asset depreciation per firm-year: the depreciation charge read from the fixed-asset note, the right-of-use depreciation, the prior-year fixed-asset and right-of-use balances, the roll-forward reconciliation difference, the year-on-year change and the group the row was audited under. It is the documented basis of the D&A burden in the decomposition.

Rows: 226. Columns: 25. Status: current. Writer: not deposited (working-tree reconciliation script); read by code/estimation/rq2_decomp.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `dep_fa_x` | float64 | 1 |
| `am_ia_cf` | float64 | 1 |
| `am_lt_cf` | float64 | 1 |
| `dep_fa_fixed_asset_verified` | float64 | 1 |
| `fa_prev` | float64 | 2 |
| `dep_rou_verified` | float64 | 1 |
| `rou_prev` | float64 | 2 |
| `rou_merged` | float64 | 1 |
| `ia_cur` | float64 | 1 |
| `lt_cur` | float64 | 6 |
| `np_cur` | float64 | 1 |
| `np_prev` | float64 | 3 |
| `note` | str | 98 |
| `grp` | str | 0 |
| `np_exp` | float64 | 1 |
| `np_rel_diff` | float64 | 1 |
| `prev_fa_cur` | float64 | 25 |
| `prev_year` | float64 | 24 |
| `prev_rou_cur` | float64 | 25 |
| `fa_roll_reldiff` | float64 | 27 |
| `fa_roll_absdiff` | float64 | 27 |
| `yoy_change` | float64 | 26 |
| `dep_fa_y` | float64 | 1 |

## `divergence_event_match.csv`

Consecutive-year pairs (200 rows): the level and change of revenue, parent-attributable net profit and net margin, the rate-sign divergence flag, the event type and the match status of the pair against the fee records.

Rows: 200. Columns: 22. Status: current. Writer: code/estimation/stage1_event_bridge.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `tier` | str | 0 |
| `tier_l` | str | 0 |
| `revenue` | float64 | 0 |
| `revenue_l` | float64 | 0 |
| `d_revenue` | float64 | 0 |
| `np_parent_amt` | float64 | 0 |
| `np_parent_amt_l` | float64 | 0 |
| `d_np_parent` | float64 | 0 |
| `net_margin` | float64 | 0 |
| `net_margin_l` | float64 | 0 |
| `d_net_margin` | float64 | 0 |
| `rev_growth` | bool | 0 |
| `divergence` | bool | 0 |
| `event_type` | str | 0 |
| `complete` | bool | 0 |
| `complete_l` | bool | 0 |
| `flag` | str | 0 |
| `flag_l` | str | 0 |
| `match_status` | str | 0 |
| `match_reason` | str | 184 |

## `event_accounting_bridge.csv`

Matched events only (98 rows): changes in revenue, parent profit, adjusted profit and each of the four deductions, in levels and scaled by lagged revenue, plus the residual of the bridge.

Rows: 98. Columns: 22. Status: current. Writer: code/estimation/stage1_event_bridge.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `tier` | str | 0 |
| `event_type` | str | 0 |
| `match_status` | str | 0 |
| `revenue` | float64 | 0 |
| `revenue_l` | float64 | 0 |
| `d_revenue` | float64 | 0 |
| `d_rev_pct` | float64 | 0 |
| `d_np_parent` | float64 | 0 |
| `d_np_pct` | float64 | 0 |
| `d_adj` | float64 | 0 |
| `d_minority` | float64 | 0 |
| `d_interest` | float64 | 0 |
| `d_impair` | float64 | 0 |
| `d_da` | float64 | 0 |
| `residual` | float64 | 0 |
| `d_adj_pct_lrev` | float64 | 0 |
| `d_minority_pct_lrev` | float64 | 0 |
| `d_interest_pct_lrev` | float64 | 0 |
| `d_impair_pct_lrev` | float64 | 0 |
| `d_da_pct_lrev` | float64 | 0 |

## `event_accounting_summary.csv`

Mean and median of the bridge components by event type.

Rows: 4. Columns: 15. Status: current. Writer: code/estimation/stage1_event_bridge.py.

| Column | Type | Missing |
|---|---|---:|
| `event_type` | str | 0 |
| `stat` | str | 0 |
| `n` | int64 | 0 |
| `d_revenue` | float64 | 0 |
| `d_np_parent` | float64 | 0 |
| `d_adj` | float64 | 0 |
| `d_minority` | float64 | 0 |
| `d_interest` | float64 | 0 |
| `d_impair` | float64 | 0 |
| `d_da` | float64 | 0 |
| `d_adj_pct_lrev` | float64 | 0 |
| `d_minority_pct_lrev` | float64 | 0 |
| `d_interest_pct_lrev` | float64 | 0 |
| `d_impair_pct_lrev` | float64 | 0 |
| `d_da_pct_lrev` | float64 | 0 |

## `event_match_coverage.csv`

Funnel of the event matching: successive steps and how many pairs remain at each.

Rows: 8. Columns: 3. Status: current. Writer: code/estimation/stage1_event_bridge.py.

| Column | Type | Missing |
|---|---|---:|
| `step` | str | 0 |
| `n` | int64 | 0 |
| `note` | str | 0 |

## `event_unmatched_reasons.csv`

Number of unmatched pairs by event type and reason.

Rows: 8. Columns: 3. Status: current. Writer: code/estimation/stage1_event_bridge.py.

| Column | Type | Missing |
|---|---|---:|
| `event_type` | str | 0 |
| `match_reason` | str | 0 |
| `n` | int64 | 0 |

## `fin_miss.csv`

Missing-item matrix over the 225 usable statement records: `miss` lists the absent items of the 28, `n_miss` counts them.

Rows: 225. Columns: 4. Status: v1.6 leftover. Writer: code/parse_fin.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `miss` | str | 0 |
| `n_miss` | int64 | 0 |

## `fin_panel.csv`

Statement items in wide form, one column per item, as first parsed from the notes tables, before adjudication.

Rows: 226. Columns: 31. Status: v1.6 leftover. Writer: code/parse_fin.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `unit_scale` | float64 | 0 |
| `revenue` | float64 | 2 |
| `total_revenue` | float64 | 17 |
| `net_profit` | float64 | 1 |
| `np_parent` | float64 | 12 |
| `ar` | float64 | 16 |
| `other_ar` | float64 | 9 |
| `inventory` | float64 | 5 |
| `fa` | float64 | 2 |
| `cip` | float64 | 27 |
| `ia` | float64 | 5 |
| `ip` | float64 | 80 |
| `rou` | float64 | 133 |
| `gw` | float64 | 98 |
| `st_loan` | float64 | 73 |
| `lt_loan` | float64 | 65 |
| `bond` | float64 | 186 |
| `ncl_due1y` | float64 | 68 |
| `lease_liab` | float64 | 129 |
| `fin_exp` | float64 | 1 |
| `int_exp` | float64 | 28 |
| `int_inc` | float64 | 1 |
| `asset_imp` | float64 | 84 |
| `credit_imp` | float64 | 116 |
| `dep_fa` | float64 | 130 |
| `am_ia` | float64 | 4 |
| `am_lt` | float64 | 7 |
| `staff_pay` | float64 | 4 |
| `cash_staff` | float64 | 118 |

## `fin_panel_clean.csv`

The cleaned statement panel (226 rows, 40 columns): the 28 statement items plus revenue and its audit fields, a source flag for each of the five decomposition items, and a correction flag. Byte-identical to the output of code/build_clean.py.

Rows: 226. Columns: 40. Status: current. Writer: code/build_clean.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `unit_scale` | float64 | 0 |
| `revenue` | float64 | 0 |
| `total_revenue` | float64 | 0 |
| `net_profit` | float64 | 1 |
| `np_parent` | float64 | 3 |
| `ar` | float64 | 16 |
| `other_ar` | float64 | 9 |
| `inventory` | float64 | 5 |
| `fa` | float64 | 2 |
| `cip` | float64 | 27 |
| `ia` | float64 | 5 |
| `ip` | float64 | 80 |
| `rou` | float64 | 133 |
| `gw` | float64 | 98 |
| `st_loan` | float64 | 73 |
| `lt_loan` | float64 | 65 |
| `bond` | float64 | 186 |
| `ncl_due1y` | float64 | 68 |
| `lease_liab` | float64 | 129 |
| `fin_exp` | float64 | 1 |
| `int_exp` | float64 | 18 |
| `int_inc` | float64 | 1 |
| `asset_imp` | float64 | 16 |
| `credit_imp` | float64 | 82 |
| `dep_fa` | float64 | 130 |
| `am_ia` | float64 | 4 |
| `am_lt` | float64 | 7 |
| `staff_pay` | float64 | 4 |
| `cash_staff` | float64 | 118 |
| `revenue_orig` | float64 | 2 |
| `rev_source` | str | 0 |
| `rev_audit_status` | str | 0 |
| `net_profit_src` | str | 0 |
| `np_parent_src` | str | 0 |
| `int_exp_src` | str | 0 |
| `asset_imp_src` | str | 0 |
| `credit_imp_src` | str | 0 |
| `num_fix_flag` | str | 46 |

## `fin_vs_em.csv`

Cross-check of the parsed revenue and net profit against a vendor database for the firm-years where both exist.

Rows: 120. Columns: 8. Status: v1.6 leftover. Writer: code/verify_fin.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `revenue_pdf` | float64 | 0 |
| `revenue_em` | float64 | 0 |
| `revenue_diff` | float64 | 0 |
| `net_profit_pdf` | float64 | 0 |
| `net_profit_em` | float64 | 0 |
| `net_profit_diff` | float64 | 0 |

## `h2_miss_sensitivity.csv`

v1.6 zero-fill sensitivity: baseline drop-missing against setting T1 and T2 items to zero. Not used in the current analysis, which drops incomplete firm-years instead; the only items counted as zero are the two impairment lines (see `docs/MISSING_DATA.md`).

Rows: 2. Columns: 13. Status: v1.6 leftover. Writer: not deposited (`tools/miss_typology.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `spec` | str | 0 |
| `n` | int64 | 0 |
| `firms` | int64 | 0 |
| `r2` | float64 | 0 |
| `da_int` | float64 | 0 |
| `da_int_se` | float64 | 0 |
| `da_int_p` | float64 | 0 |
| `int_burden` | float64 | 0 |
| `int_burden_se` | float64 | 0 |
| `int_burden_p` | float64 | 0 |
| `impair` | float64 | 0 |
| `impair_se` | float64 | 0 |
| `impair_p` | float64 | 0 |

## `h2_op_layer.csv`

Retired operating-layer regressions (n = 141 era), superseded by stage2_appendix_a_n140.csv and stage5_robust_n140.csv.

Rows: 18. Columns: 16. Status: n = 141 sample. Writer: code/estimation/h2_op_layer.py.

| Column | Type | Missing |
|---|---|---:|
| `design` | str | 0 |
| `dep` | str | 0 |
| `var` | str | 0 |
| `coef` | float64 | 0 |
| `se_cr1` | float64 | 0 |
| `p_normal` | float64 | 0 |
| `p_t` | float64 | 0 |
| `se_cr2` | float64 | 0 |
| `p_cr2` | float64 | 0 |
| `p_boot` | float64 | 0 |
| `star_conservative4` | str | 9 |
| `n` | int64 | 0 |
| `G` | int64 | 0 |
| `r2_lsdv` | float64 | 0 |
| `r2_within` | float64 | 0 |
| `within_coef_check` | float64 | 0 |

## `h2_panel.csv`

Explanatory variables for the H2 regressions, one row per firm-year: net margin, cash-flow margin, profit gap, D&A intensity, interest burden, debt stock, long-asset share, turnover, impairment burden, capex intensity, ROA proxy and operating cash flow.

Rows: 226. Columns: 16. Status: current. Writer: not deposited (`tools/build_h2.py` in the working tree); read by code/estimation/stage2_supplement.py and stage5_robust_n140.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `tier` | str | 0 |
| `revenue` | float64 | 0 |
| `net_margin` | float64 | 1 |
| `cfo_margin` | float64 | 1 |
| `profit_gap` | float64 | 1 |
| `da_int` | float64 | 1 |
| `int_burden` | float64 | 18 |
| `debt_stock` | float64 | 22 |
| `long_assets` | float64 | 1 |
| `turnover` | float64 | 1 |
| `impair` | float64 | 1 |
| `capex_int` | float64 | 2 |
| `roa_proxy` | float64 | 1 |
| `cfo` | float64 | 1 |

## `h2_results.csv`

Retired main H2 regressions (n = 141 era). Superseded by stage2_appendix_a_n140.csv.

Rows: 37. Columns: 9. Status: n = 141 sample. Writer: not deposited (no writer in this deposit); read as the cross-check reference by code/estimation/h2_op_layer.py.

| Column | Type | Missing |
|---|---|---:|
| `spec` | str | 0 |
| `n` | int64 | 0 |
| `dep` | str | 0 |
| `var` | str | 0 |
| `coef` | float64 | 0 |
| `se` | float64 | 0 |
| `t` | float64 | 0 |
| `p` | float64 | 0 |
| `r2_within_proxy` | float64 | 0 |

## `h2_robust.csv`

Retired robustness grid (n = 141 era). Superseded by stage5_robust_n140.csv.

Rows: 31. Columns: 8. Status: n = 141 sample. Writer: code/estimation/h2_robust.py.

| Column | Type | Missing |
|---|---|---:|
| `test` | str | 0 |
| `var` | str | 0 |
| `coef` | float64 | 0 |
| `se` | float64 | 3 |
| `t` | float64 | 6 |
| `p` | str | 3 |
| `n` | int64 | 0 |
| `G` | int64 | 0 |

## `h2_sample_flow.csv`

The six sample-construction steps S0-S5 with the rule, the number of records, the number of firms and a note. Reported in Table A2 and docs/MISSING_DATA.md.

Rows: 6. Columns: 5. Status: current. Writer: not deposited (`tools/miss_typology.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `step` | str | 0 |
| `rule` | str | 0 |
| `n` | int64 | 0 |
| `firms` | int64 | 0 |
| `note` | str | 0 |

## `incremental_r2.csv`

Retired incremental explanatory content table (n = 138 era, with the cross-validated AUC columns). Superseded by stage5_incremental_n140.csv.

Rows: 6. Columns: 24. Status: retired. Writer: not deposited (written by the withdrawn v1.6 `incremental_r2.py`); no writer in this deposit.

| Column | Type | Missing |
|---|---|---:|
| `design` | str | 0 |
| `sample` | str | 0 |
| `trim` | str | 0 |
| `n` | int64 | 0 |
| `r2_revenue_only` | float64 | 2 |
| `adj_r2_revenue_only` | float64 | 2 |
| `r2_revenue_plus_burdens` | float64 | 2 |
| `adj_r2_revenue_plus` | float64 | 2 |
| `r2_burdens_only` | float64 | 2 |
| `delta_r2` | float64 | 2 |
| `delta_adj_r2` | float64 | 2 |
| `partial_f_p` | float64 | 2 |
| `n_decoupled` | float64 | 4 |
| `base_rate` | float64 | 4 |
| `pseudo_r2_revenue_only` | float64 | 4 |
| `pseudo_r2_revenue_plus_burdens` | float64 | 4 |
| `pseudo_r2_burdens_only` | float64 | 4 |
| `lr_chi2` | float64 | 4 |
| `lr_p` | float64 | 4 |
| `cv_auc_revenue_only` | float64 | 4 |
| `cv_auc_revenue_plus_burdens` | float64 | 4 |
| `cv_auc_burdens_only` | float64 | 4 |
| `cv_auc_sd_rev` | float64 | 4 |
| `cv_auc_sd_both` | float64 | 4 |

## `level_sign.csv`

Amount-based divergence classification: for each scope (Tier A and pooled) and each definition, the 2x2 counts of up/down revenue against up/down parent profit, the total and the divergence rate.

Rows: 8. Columns: 8. Status: current. Writer: not deposited (`tools/level_sign.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `scope` | str | 0 |
| `kind` | str | 0 |
| `up_up` | float64 | 2 |
| `up_dn` | int64 | 0 |
| `dn_up` | int64 | 0 |
| `dn_dn` | float64 | 2 |
| `n` | float64 | 2 |
| `div_rate_pct` | float64 | 0 |

## `mgmt_summary.csv`

Management-discussion parsing summary per annual report: pages, hits, hit pages and unparsed pages.

Rows: 120. Columns: 6. Status: v1.6 leftover. Writer: code/parse_mgmt.py (with code/extract_mgmt.py).

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `pages` | int64 | 0 |
| `n_hits` | int64 | 0 |
| `hit_pages` | int64 | 0 |
| `unparsed_pages` | int64 | 0 |

## `miss_rowclass.csv`

Record-level class of the missing items: the number missing, the dominant class (T1-T5) and a detail string.

Rows: 225. Columns: 5. Status: current. Writer: not deposited (`tools/miss_typology.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `n_miss` | int64 | 0 |
| `top_class` | str | 0 |
| `detail` | str | 0 |

## `miss_typology.csv`

Item-level missing-data typology over the 225 usable records: number missing, share, split at 2019, dominant class and class mix.

Rows: 28. Columns: 7. Status: current. Writer: not deposited (`tools/miss_typology.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `field` | str | 0 |
| `n_missing` | int64 | 0 |
| `pct` | float64 | 0 |
| `pre2019` | int64 | 0 |
| `post2019` | int64 | 0 |
| `class_main` | str | 0 |
| `class_mix` | str | 0 |

## `overlap_check.csv`

v1.6 overlap checks between the statement items and the vendor database.

Rows: 19. Columns: 4. Status: v1.6 leftover. Writer: not deposited (`tools/overlap_check.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `check` | str | 0 |
| `value` | float64 | 0 |
| `n` | int64 | 0 |
| `note` | str | 0 |

## `panel_annual_2015_2025_v2.csv`

Firm-year panel, 24 firms x 11 years: revenue, parent net profit, ROE, the vendor growth fields, gross margin, tier, unit, revenue source and fetch time. The starting point of the sample construction.

Rows: 264. Columns: 13. Status: current. Writer: code/build_panel2.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `name` | str | 0 |
| `tier` | str | 0 |
| `year` | int64 | 0 |
| `revenue` | float64 | 0 |
| `net_profit` | float64 | 0 |
| `roe` | float64 | 0 |
| `rev_yoy` | float64 | 1 |
| `np_yoy` | float64 | 1 |
| `gross_margin` | float64 | 0 |
| `unit` | str | 0 |
| `revenue_src` | str | 0 |
| `fetched_at` | str | 0 |

## `pdf_manifest.csv`

Retrieval and screening record of the annual-report PDFs: firm, year, kind, title, announcement date, URL, path, size, hash, content type, magic bytes and status.

Rows: 325. Columns: 15. Status: v1.6 leftover. Writer: code/collect_w1.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `name` | str | 0 |
| `year` | int64 | 0 |
| `kind` | str | 120 |
| `title` | str | 11 |
| `art_code` | str | 14 |
| `notice_date` | str | 14 |
| `url` | str | 14 |
| `path` | str | 14 |
| `bytes` | float64 | 14 |
| `sha256` | str | 14 |
| `content_type` | str | 14 |
| `pdf_magic` | object | 14 |
| `status` | str | 0 |
| `fetched_at` | str | 0 |

## `rq1_stats.csv`

RQ1 summary by scope: firms, observations, growth observations, counts and share of the divergence, the two correlations and the four cells of the rate-sign classification.

Rows: 4. Columns: 12. Status: current. Writer: code/rq1_stats.py.

| Column | Type | Missing |
|---|---|---:|
| `scope` | str | 0 |
| `firms` | int64 | 0 |
| `obs` | int64 | 0 |
| `growth_n` | int64 | 0 |
| `n_up_dn` | int64 | 0 |
| `pct_up_dn` | float64 | 0 |
| `corr_level` | float64 | 0 |
| `corr_growth` | float64 | 0 |
| `up_up` | int64 | 0 |
| `up_dn` | int64 | 0 |
| `dn_up` | int64 | 0 |
| `dn_dn` | int64 | 0 |

## `rq2_by_firm.csv`

Firm-level means of the decomposition (17 firms).

Rows: 17. Columns: 9. Status: current. Writer: code/estimation/rq2_decomp.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `n` | int64 | 0 |
| `net_margin` | float64 | 0 |
| `adj_margin` | float64 | 0 |
| `minority` | float64 | 0 |
| `int_burden` | float64 | 0 |
| `impair` | float64 | 0 |
| `da_int` | float64 | 0 |
| `gap` | float64 | 0 |

## `rq2_decomp.csv`

The accounting decomposition, one row per usable firm-year: revenue, net margin, adjusted margin, minority interests, interest burden, impairment burden, D&A intensity, the missing-item flag, the identity check and the completeness flag.

Rows: 225. Columns: 13. Status: current. Writer: code/estimation/rq2_decomp.py; read and checked by code/estimation/stage2_supplement.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `tier` | str | 0 |
| `revenue` | float64 | 0 |
| `net_margin` | float64 | 0 |
| `adj_margin` | float64 | 0 |
| `minority` | float64 | 0 |
| `int_burden` | float64 | 0 |
| `impair` | float64 | 0 |
| `da_int` | float64 | 0 |
| `flag` | str | 0 |
| `check` | float64 | 0 |
| `complete` | bool | 0 |

## `rq2_loss_years.csv`

Subset of the decomposition for the firm-years where parent profit fell, with the gross deduction total.

Rows: 67. Columns: 14. Status: current. Writer: code/estimation/rq2_decomp.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `tier` | str | 0 |
| `revenue` | float64 | 0 |
| `net_margin` | float64 | 0 |
| `adj_margin` | float64 | 0 |
| `minority` | float64 | 0 |
| `int_burden` | float64 | 0 |
| `impair` | float64 | 0 |
| `da_int` | float64 | 0 |
| `flag` | str | 0 |
| `check` | float64 | 0 |
| `complete` | bool | 0 |
| `gross_ded` | float64 | 0 |

## `rq2_summary.csv`

Pooled and tier means of the decomposition.

Rows: 11. Columns: 9. Status: current. Writer: code/estimation/rq2_decomp.py.

| Column | Type | Missing |
|---|---|---:|
| `scope` | str | 0 |
| `n` | int64 | 0 |
| `net_margin` | float64 | 0 |
| `adj_margin` | float64 | 0 |
| `minority` | float64 | 0 |
| `int_burden` | float64 | 0 |
| `impair` | float64 | 0 |
| `da_int` | float64 | 0 |
| `gap` | float64 | 0 |

## `rq3_descriptive.csv`

RQ3 descriptives in long form: dimension, group, metric and value (coverage, fees, fee-to-revenue ratios, case detail).

Rows: 66. Columns: 4. Status: current. Writer: code/rq3_stats.py.

| Column | Type | Missing |
|---|---|---:|
| `dimension` | str | 0 |
| `group` | str | 0 |
| `metric` | str | 0 |
| `value` | float64 | 0 |

## `rq3_protocols.csv`

The 39 protocols used in the RQ3 descriptives: firm, counterparty, scope, nature, channel, dates, number of reports and fee series.

Rows: 39. Columns: 9. Status: current. Writer: code/rq3_stats.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `counterparty` | str | 0 |
| `scope` | str | 0 |
| `nature` | str | 0 |
| `channel` | str | 0 |
| `start_date` | str | 0 |
| `end_date` | str | 14 |
| `n_reports` | int64 | 0 |
| `fee_series` | str | 0 |

## `stage0_numerator_ledger.csv`

Stage-0 adjudication of the five decomposition items, one row per firm-year and item (226 x 5): status, value before and after adjudication, source, rule, flag, whether it changed and a source snippet.

Rows: 1130. Columns: 11. Status: current. Writer: not deposited (`tools/make_numerator_ledger.py` in the working tree); read by code/build_clean.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `item` | str | 0 |
| `status` | str | 0 |
| `old_value` | float64 | 241 |
| `new_value` | float64 | 120 |
| `src` | str | 0 |
| `rule` | str | 0 |
| `flag` | str | 852 |
| `changed` | int64 | 0 |
| `snip` | str | 177 |

## `stage0_revenue_audit.csv`

Stage-0 revenue adjudication, one row per firm-year: the parsed revenue and total revenue, the revenue read from the PDF with page and snippet, relative differences, status, adjudication and the clean revenue value.

Rows: 226. Columns: 14. Status: current. Writer: not deposited (stage-0 revenue audit script in the working tree); read by code/build_clean.py.

| Column | Type | Missing |
|---|---|---:|
| `code` | int64 | 0 |
| `year` | int64 | 0 |
| `fin_revenue` | float64 | 2 |
| `fin_total_revenue` | float64 | 17 |
| `pdf_total_revenue` | float64 | 0 |
| `pdf_page` | int64 | 0 |
| `pdf_source` | str | 0 |
| `pdf_snip` | str | 0 |
| `status` | str | 0 |
| `rel_diff_rev` | float64 | 2 |
| `rel_diff_tr` | float64 | 17 |
| `adjudication` | str | 0 |
| `revenue_clean` | float64 | 0 |
| `note` | str | 224 |

## `stage2_appendix_a_n140.csv`

Appendix Table A1 at n = 140: single-burden, joint and alternative-dependent-variable regressions, with the four p values and the most conservative star.

Rows: 12. Columns: 16. Status: current. Writer: code/estimation/stage2_final_n140.py.

| Column | Type | Missing |
|---|---|---:|
| `design` | str | 0 |
| `dep` | str | 0 |
| `var` | str | 0 |
| `coef` | float64 | 0 |
| `se_cr1` | float64 | 0 |
| `p_normal` | float64 | 0 |
| `p_t` | float64 | 0 |
| `se_cr2` | float64 | 0 |
| `p_cr2` | float64 | 0 |
| `p_boot` | float64 | 0 |
| `star_conservative4` | str | 5 |
| `n` | int64 | 0 |
| `G` | int64 | 0 |
| `r2_lsdv` | float64 | 0 |
| `r2_within` | float64 | 0 |
| `within_coef_check` | float64 | 0 |

## `stage2_coef_vs_minus1.csv`

Retired test of each burden coefficient against -1 (n = 141 era). Superseded by stage5_minus1_n140.csv.

Rows: 3. Columns: 10. Status: n = 141 sample. Writer: code/estimation/stage2_supplement.py.

| Column | Type | Missing |
|---|---|---:|
| `var` | str | 0 |
| `coef` | float64 | 0 |
| `se_cr1` | float64 | 0 |
| `diff_from_minus1` | float64 | 0 |
| `t` | float64 | 0 |
| `p_normal` | float64 | 0 |
| `p_t_G1` | float64 | 0 |
| `p_wild_boot` | float64 | 0 |
| `n` | int64 | 0 |
| `G` | int64 | 0 |

## `stage2_construction_audit.csv`

Construction audit of the burden variables: 22 checks (identity residual, coverage, counts, thresholds) with their values.

Rows: 22. Columns: 2. Status: current. Writer: code/estimation/stage2_supplement.py.

| Column | Type | Missing |
|---|---|---:|
| `item` | str | 0 |
| `value` | float64 | 0 |

## `stage2_excl_603099.csv`

Sensitivity of the three coefficients to dropping 603099/2022: the coefficient at n = 141 and n = 140, the standard errors, the p values and the change.

Rows: 3. Columns: 13. Status: current. Writer: code/estimation/stage2_supplement.py.

| Column | Type | Missing |
|---|---|---:|
| `var` | str | 0 |
| `coef_141` | float64 | 0 |
| `coef_140` | float64 | 0 |
| `se_141` | float64 | 0 |
| `se_140` | float64 | 0 |
| `p_141` | float64 | 0 |
| `p_140` | float64 | 0 |
| `p_boot_140` | float64 | 0 |
| `delta` | float64 | 0 |
| `n` | int64 | 0 |
| `G` | int64 | 0 |
| `r2_within_141` | float64 | 0 |
| `r2_within_140` | float64 | 0 |

## `stage2_rq1_sensitivity.csv`

Window and data-source sensitivity of the RQ1 classification.

Rows: 12. Columns: 6. Status: current. Writer: code/estimation/stage2_supplement.py.

| Column | Type | Missing |
|---|---|---:|
| `scope` | str | 0 |
| `window` | str | 0 |
| `n` | int64 | 0 |
| `firms` | int64 | 0 |
| `up_dn` | int64 | 0 |
| `rate_pct` | float64 | 0 |

## `stage5_incremental_n140.csv`

Incremental explanatory content at n = 140: R2 with revenue only, with revenue and the burdens, and with the burdens only, the partial F p value, the decoupled-event rates and the cross-validated AUC of the linear and binary designs.

Rows: 3. Columns: 19. Status: current. Writer: code/estimation/stage5_robust_n140.py.

| Column | Type | Missing |
|---|---|---:|
| `design` | str | 0 |
| `trim` | str | 0 |
| `n` | int64 | 0 |
| `r2_rev` | float64 | 1 |
| `r2_both` | float64 | 1 |
| `r2_burdens_only` | float64 | 1 |
| `delta_r2` | float64 | 1 |
| `delta_adj_r2` | float64 | 1 |
| `partial_f_p` | float64 | 1 |
| `n_decoupled` | float64 | 2 |
| `base_rate` | float64 | 2 |
| `pseudo_r2_rev` | float64 | 2 |
| `pseudo_r2_both` | float64 | 2 |
| `pseudo_r2_burdens_only` | float64 | 2 |
| `lr_chi2` | float64 | 2 |
| `lr_p` | float64 | 2 |
| `cv_auc_rev` | float64 | 2 |
| `cv_auc_both` | float64 | 2 |
| `cv_auc_burdens_only` | float64 | 2 |

## `stage5_minus1_n140.csv`

Test of each burden coefficient against -1 at n = 140: the coefficient, b + 1, the t statistic, the normal, t(16) and wild-bootstrap p values.

Rows: 3. Columns: 10. Status: current. Writer: not deposited (regenerated during an earlier revision; no writer in this deposit).

| Column | Type | Missing |
|---|---|---:|
| `var` | str | 0 |
| `coef` | float64 | 0 |
| `se` | float64 | 0 |
| `b_plus_1` | float64 | 0 |
| `t` | float64 | 0 |
| `p_normal` | float64 | 0 |
| `p_t16` | float64 | 0 |
| `p_wild_boot` | float64 | 0 |
| `n` | int64 | 0 |
| `G` | int64 | 0 |

## `stage5_robust_n140.csv`

Table 4 robustness grid at n = 140 (79 rows): baseline, leave-one-firm-out, period splits, subsamples, alternative definitions and the pooled specification, each with coefficient, standard error, t, the three p values and the sample size.

Rows: 82. Columns: 10. Status: current. Writer: code/estimation/stage5_robust_n140.py.

| Column | Type | Missing |
|---|---|---:|
| `tag` | str | 0 |
| `var` | str | 0 |
| `coef` | float64 | 0 |
| `se` | float64 | 0 |
| `t` | float64 | 0 |
| `p_normal` | float64 | 3 |
| `p_t` | float64 | 3 |
| `p_boot` | float64 | 76 |
| `n` | int64 | 0 |
| `G` | int64 | 0 |

## `stats_manifest.csv`

v1.6 retrieval record of the aggregate industry statistics used in the screening stage.

Rows: 12. Columns: 11. Status: v1.6 leftover. Writer: not deposited (`tools/collect_stats.py` in the working tree).

| Column | Type | Missing |
|---|---|---:|
| `table` | str | 0 |
| `year` | int64 | 0 |
| `url` | str | 0 |
| `referer` | str | 0 |
| `path` | str | 0 |
| `bytes` | int64 | 0 |
| `sha256` | str | 0 |
| `content_type` | str | 0 |
| `status` | str | 0 |
| `fetched_at` | str | 0 |
| `note` | str | 0 |
