# revenue-without-residual-claims

Replication package for the study reported in *Revenue–profit divergence in China's listed
tourism firms: Measurement and accounting decomposition* (submitted to *Tourism Economics*).

The paper measures how often revenue rises while profit attributable to the parent falls in
China's listed tourism firms, whose operating rights are defined by concession and
entrusted-management contracts, and then decomposes the gap between the two growth rates
into the accounting lines that absorb it: non-controlling interests, interest burden, asset
and credit impairment, and depreciation and amortisation. It asks three questions: how
large the divergence is under two alternative definitions (RQ1), which lines carry it
(RQ2), and what the fee clauses of the underlying contracts look like (RQ3).

This repository holds the derived data, the coding documentation, the analysis scripts and
a verification script. The manuscript sources, the typeset PDF and the figures are not
deposited here.

Repository: <https://github.com/ristar2018/revenue-without-residual-claims>.
Citation metadata is in `CITATION.cff`.

**Version.** This deposit is the v2 release (2026-12-21). It replaces the earlier v1.6
release, which is archived at tag `v1.6`; see [Version history](#version-history) for what
changed and which files are leftovers from it.

## Headline numbers

| Item | Value |
|---|---|
| Listed firms / firm-years | 24 / 264 (2015–2025) |
| Firm-years with calculable growth | 240 |
| Revenue up, profit down — rate-sign criterion (headline) | 68 of 240 (28.3%) |
| Same, Tier A operators (17 firms) | 45 of 170 (26.5%) |
| Same, Tier B / Tier C operators | 12 of 40 (30.0%) / 11 of 30 (36.7%) |
| Revenue up, profit down — amount criterion (companion) | 40 of 240 (16.7%) |
| Same, Tier A | 27 of 170 (15.9%) |
| Firm-years in which the two definitions disagree | 75 of 240 (31.3%) |
| Correlation of revenue and profit: levels / growth rates | 0.198 / 0.118 |
| Firm-year statements screened (2015–2024) | 226 |
| Firm-years with all five decomposition items | 206 |
| Divergence events matched to a full accounting bridge | 98 |
| Estimation sample, deduction-line model | 140 (17 firms) |
| Fee records coded from annual reports | 99 (7 firms, 32 reports) |
| Agreement-level protocol records | 39 |

## What is here

```
data/              47 CSV files: panels, stage-0 ledgers, result tables, audit records
code/              measurement, parsing, cleaning and descriptive scripts
code/estimation/   archived estimation scripts (they write over data/ when run)
checks/            verify_numbers_v2.py: independent recomputation of the reported numbers
docs/              coding manual, clause inventory, screening log, robustness, missing data
environment.md     interpreter and library versions of the frozen outputs
CITATION.cff       citation metadata
```

`checks/verify_numbers_v2.py` imports no other script: it recomputes each reported quantity
from the CSVs and compares it with the frozen value (Table 1 classification, sample flow,
event matching, accounting bridge, Table 3, Table 4 and its leave-one-out fits, a from-scratch
re-fit of the two-way fixed-effects model with a hand-computed CR1 standard error, the
coefficient-versus-−1 tests, Appendix Table A1, the RQ3 descriptives).

`code/estimation/` holds the six scripts that produced the frozen estimation files. They
**overwrite** the files in `data/` and drop a short log in `audit/` (git-ignored), so copy the
repository first if you want to re-run them. Each locates the repository root by walking up
to the folder that contains `data/`.

The underlying annual reports are public filings distributed by CNINFO (巨潮资讯). They are
not redistributed here; `code/collect_w1.py` retrieves them from the public endpoint and
`data/pdf_manifest.csv` records the exact documents used. The year-by-year coding of the
contract clauses and of the statement items is documented in `docs/`.

## Reproducing the results

Python 3.14.6 with pandas, numpy, scipy, statsmodels, scikit-learn and matplotlib; see
`environment.md` for the exact versions. No network access is needed. Run from the
repository root; every script locates `data/` on its own.

```
python checks/verify_numbers_v2.py     # read-only: 178 numeric checks on data/
python code/rq1_stats.py               # divergence counts under both criteria -> data/rq1_stats.csv
python code/rq3_stats.py               # contract descriptives -> data/rq3_*.csv
python code/build_clean.py             # rebuild data/fin_panel_clean.csv from fin_panel.csv + stage-0 ledgers
cd code/estimation
python stage1_event_bridge.py          # event matching and the accounting bridge
python stage2_final_n140.py            # re-estimation at n = 140 (Appendix Table A1)
python stage2_supplement.py            # sensitivity, coefficient-versus-−1 tests, construction audit
python stage5_robust_n140.py           # Table 4 robustness grid (999 wild-bootstrap draws per coefficient)
python h2_op_layer.py                  # operating-layer margin specifications
python h2_robust.py                    # inference references for the main model
```

`checks/verify_numbers_v2.py -v` lists every individual check. The scripts in `code/`
reproduce their CSV outputs byte-for-byte; the six scripts in `code/estimation/` reproduce
the frozen estimation files byte-for-byte as well, except that `stage2_supplement.py` also
writes an intermediate `stage2_appendix_a.csv` (n = 141, before the 603099/2022 exclusion)
that is not part of the deposit.

Collection and parsing (`collect_w1.py`, `dump_text.sh`, `parse_fin.py`, `parse_cashflow.py`,
`extract_mgmt.py`, `finalize_contract4.py`) need network access to CNINFO and the PDF text
dumps; they document how the derived files were produced rather than being needed to
reproduce the estimates.

## Conventions

* Sample: 24 A-share listed tourism firms, 2015–2025, 264 firm-years; the first year of each
  firm has no calculable change, leaving 240 changes.
* Divergence: revenue up and parent-attributable net profit down. The rate-sign
  classification uses percentage changes computed from levels (not the vendor growth field);
  the amount classification uses the change in the reported amount. Both are reported; the
  headline uses the rate-sign definition.
* Decomposition identity: adjusted margin = net margin + minority interests + interest
  burden + impairment + D&A, verified to 1e-9 (largest absolute residual 4.4e-16 over the
  206 firm-years with all five items).
* Estimation sample: Tier A operators, complete cases, winsorised at ±5; n = 140, G = 17
  firms (603099/2022 excluded, parent net profit missing).
* Inference: two-way (firm and year) fixed effects, standard errors clustered by firm with
  the CR1 small-sample correction, t reference distribution with G − 1 = 16 degrees of
  freedom, wild cluster bootstrap with 999 replications and the null imposed, seed 20261112.
* No imputation: missing items are left missing and the affected firm-years are dropped, with
  the resulting sample flow reported in `data/h2_sample_flow.csv` and `docs/MISSING_DATA.md`.
  One convention sits beside that rule: the impairment burden adds `asset_imp` and `credit_imp`
  in absolute value and an absent line counts as zero (an absent `credit_imp` is mostly the
  pre-2019 line that did not exist yet, an absent `asset_imp` mostly a zero balance). It is
  spelled out in `docs/MISSING_DATA.md` and checked by `checks/verify_numbers_v2.py`.

## Data files

`data/` holds 47 CSV files. `data/CODEBOOK.md` is the full inventory: every file, its row
count, its columns and the script that writes it. The main ones:

| File | Rows | Content |
|---|---:|---|
| `panel_annual_2015_2025_v2.csv` | 264 | Firm-year panel 2015–2025: revenue, parent net profit, ROE, growth fields, tier, source flags |
| `fin_panel.csv` | 226 | Statement items as parsed from the notes tables, before adjudication |
| `fin_panel_clean.csv` | 226 | Cleaned statement-level panel (40 columns) used to build the decomposition |
| `stage0_revenue_audit.csv` | 226 | Stage-0 revenue adjudication: PDF value, source, status, clean value |
| `stage0_numerator_ledger.csv` | 1130 | Stage-0 per-cell adjudication of the five decomposition items (226 × 5) |
| `rq2_decomp.csv` | 225 | Accounting decomposition: margins, minority, interest, impairment, D&A, identity residual, completeness flag |
| `h2_panel.csv` | 226 | Explanatory variables (D&A intensity, interest burden, debt stock, asset structure, turnover, impairment, capex intensity) |
| `rq1_stats.csv` | 4 | Tier-level and pooled summary of the divergence classification |
| `level_sign.csv` | 8 | Amount-based classification and its cross-tabulation with the rate-sign one |
| `stage2_rq1_sensitivity.csv` | 12 | Window / data-source sensitivity of the classification |
| `h2_sample_flow.csv` | 6 | Sample construction steps S0–S5 with counts and rules |
| `event_match_coverage.csv`, `event_unmatched_reasons.csv` | 8 / 8 | Event-matching funnel and the reasons pairs drop out |
| `divergence_event_match.csv` | 200 | Consecutive-year pairs with match status |
| `event_accounting_bridge.csv`, `event_accounting_summary.csv` | 98 / 4 | Matched events: changes in revenue, profit and each deduction; means and medians |
| `stage5_robust_n140.csv` | 79 | Table 4 robustness grid (baseline, leave-one-out, periods, subsamples, pooled) |
| `stage5_minus1_n140.csv` | 3 | Test of each burden coefficient against −1 |
| `stage5_incremental_n140.csv` | 3 | Incremental explanatory content (R², pseudo-R², cross-validated AUC) |
| `stage2_appendix_a_n140.csv` | 12 | Appendix Table A1 (single-burden, joint, alternative dependent variables) |
| `stage2_excl_603099.csv`, `stage2_construction_audit.csv` | 3 / 22 | Sensitivity to excluding 603099; construction audit of the burden variables |
| `contract_terms_v4.csv` | 99 | Fee records extracted from 32 annual reports (contract terms, scope, amount, channel) |
| `contract_protocols.csv`, `rq3_protocols.csv` | 39 / 39 | Protocol-level aggregation of the fee records; protocol list used in the RQ3 descriptives |
| `rq3_descriptive.csv` | 66 | RQ3 descriptives: coverage, fees, fee-to-revenue ratios, case detail |
| `miss_typology.csv`, `miss_rowclass.csv`, `fin_miss.csv` | 28 / 225 / 225 | Missing-data typology and the matrix behind it |
| `cashflow_panel.csv`, `fin_vs_em.csv` | 311 / 120 | Cash-flow items; cross-check of parsed items against a vendor database |
| `pdf_manifest.csv`, `stats_manifest.csv`, `mgmt_summary.csv` | 325 / 12 / 120 | Retrieval and screening record |

`docs/` describes the data: `CODING_MANUAL.md` (every categorical value), `CLAUSE_INVENTORY.md`
(the contract clauses), `SCREENING_LOG.md` (document retrieval), `MISSING_DATA.md` (the
missing-data typology), `ROBUSTNESS.md` (Table 4 and the boundary tests).

## Version history

**v2 (2026-12-21).** Sample and estimation moved to n = 140, G = 17 (603099/2022 excluded
because parent net profit is missing); the revenue field and the five decomposition items
were re-adjudicated against the annual reports (stage 0, ledgers `stage0_revenue_audit.csv`
and `stage0_numerator_ledger.csv`); the headline definition became the rate-sign criterion,
with the amount criterion reported alongside and the cross-tabulation of the two; the event
matching and the accounting bridge were rebuilt; `docs/ROBUSTNESS.md` and
`docs/MISSING_DATA.md` were rewritten on the new numbers; the v1.6 estimation and figure
scripts were withdrawn (`build_h2.py`, `rq2_decomp.py`, `incremental_r2.py`,
`miss_typology.py`, `overlap_check.py`, `figs.py`, `figs_en.py`, `h2_robust.py`) and
replaced by `code/estimation/`.

Files kept from v1.6 because the deposit is additive: the 17 CSVs that only v1.6 produced
(`fin_panel.csv`, `fin_vs_em.csv`, `fin_miss.csv`, `cashflow_panel.csv`,
`contract_amount_check.csv`, `contract_table_totals.csv`, `contract_fee_panel.csv`,
`rq2_by_firm.csv`, `rq2_summary.csv`, `rq2_loss_years.csv`, `mgmt_summary.csv`,
`overlap_check.csv`, `pdf_manifest.csv`, `stats_manifest.csv`, `miss_typology.csv`,
`miss_rowclass.csv`, `h2_miss_sensitivity.csv`) and five retired intermediate result files
from earlier sample versions (n = 141 / 157): `h2_results.csv`, `h2_op_layer.csv`,
`h2_robust.csv`, `stage2_coef_vs_minus1.csv`, `incremental_r2.csv`. The retired files are
superseded by the n = 140 files and are cited nowhere in the manuscript; treat them as
read-only leftovers. `h2_miss_sensitivity.csv` belongs to the v1.6 zero-fill sensitivity,
which v2 dropped (no imputation).

**v1.6.** Earlier deposit, archived at tag `v1.6`
(`git checkout v1.6 -- .` restores that state, `git show v1.6:README.md` its readme).

## License

Code: MIT (`LICENSE`). Data and documentation: CC BY 4.0 (`LICENSE-DATA`).

## Contact

Mengjie Hu, hmj@hist.edu.cn
