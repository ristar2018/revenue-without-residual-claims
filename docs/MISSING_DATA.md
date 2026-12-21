# Missing statement items

## Scope

The notes tables were parsed for 28 statement items in every firm-year with a financial
statement record. Of the 226 records in the panel, 225 are usable for the decomposition
(002627/2017 is excluded because its statement is absent). The counts below are per record
over those 225 records and come from `data/fin_miss.csv` (one row per record, with the
missing items) and `data/miss_typology.csv` (one row per item, with the class).

## Classification

| Class | Definition | Records |
|---|---|---:|
| T1 | Framework-inapplicable: the item did not exist under the reporting framework in force | 54 |
| T2 | Structural zero: the item existed but routinely had a zero balance | 42 |
| T3 | Not separately presented: the amount is included under another heading | 90 |
| T4 | Extraction gap: the amount appears in the statements but was missed in collection | 35 |
| T5 | Thirteen or more of the 28 items absent in one firm-year | 4 |
| **Total** | | **225** |

The T5 rule is met by 002627/2017 (28 of 28 items, the statement itself absent), 600358/2017
(15), 600358/2018 (14) and 000069/2020 (13). Only the first is a wholly absent statement;
the other three are concentrated extraction gaps that leave part of the statement present.
Section 5.4 of the manuscript refers to the single wholly absent statement. Record-level
classes are in `data/miss_rowclass.csv`.

## Items

`pre2019` and `post2019` split the count at the 2019 reporting year, separating items
absent because a standard did not yet require them from items absent for other reasons
(`data/miss_typology.csv`).

| Variable | Missing records | Share of 225 | pre-2019 | post-2019 | Dominant class |
|---|---:|---:|---:|---:|---|
| `bond` | 186 | 82.7% | 66 | 120 | T2 |
| `rou` | 133 | 59.1% | 83 | 50 | T1 |
| `dep_fa` | 130 | 57.8% | 49 | 81 | T3 |
| `lease_liab` | 129 | 57.3% | 83 | 46 | T1 |
| `cash_staff` | 118 | 52.4% | 36 | 82 | T3 |
| `credit_imp` | 116 | 51.6% | 83 | 33 | T1 |
| `gw` | 98 | 43.6% | 40 | 58 | T2 |
| `asset_imp` | 84 | 37.3% | 1 | 83 | T2 |
| `ip` | 80 | 35.6% | 31 | 49 | T3 |
| `st_loan` | 73 | 32.4% | 29 | 44 | T4 |
| `ncl_due1y` | 68 | 30.2% | 43 | 25 | T4 |
| `lt_loan` | 65 | 28.9% | 29 | 36 | T4 |
| `int_exp` | 28 | 12.4% | 14 | 14 | T4 |
| `cip` | 27 | 12.0% | 15 | 12 | T3 |
| `total_revenue` | 17 | 7.6% | 10 | 7 | T4 |
| `ar` | 16 | 7.1% | 11 | 5 | T4 |
| `np_parent` | 12 | 5.3% | 1 | 11 | T4 |
| `other_ar` | 9 | 4.0% | 9 | 0 | T4 |
| `am_lt` | 7 | 3.1% | 1 | 6 | T4 |
| `ia` | 5 | 2.2% | 3 | 2 | T3 |
| `inventory` | 5 | 2.2% | 4 | 1 | T4 |
| `staff_pay` | 4 | 1.8% | 2 | 2 | T3 |
| `am_ia` | 4 | 1.8% | 1 | 3 | T4 |
| `revenue` | 2 | 0.9% | 1 | 1 | T4 |
| `fa` | 2 | 0.9% | 2 | 0 | T4 |
| `int_inc` | 1 | 0.4% | 1 | 0 | T4 |
| `fin_exp` | 1 | 0.4% | 1 | 0 | T4 |
| `net_profit` | 1 | 0.4% | 1 | 0 | T4 |

## What constrained the sample

The deduction ratios are built from the income statement and the supplementary cash flow
disclosures. The balance sheet items with the highest missing rates (`bond`, `rou`,
`lease_liab`, `gw`, `st_loan`, `ncl_due1y`, `lt_loan`) therefore do not enter the
estimation sample, and their absence does not remove any record.

Two components did bind:

* **Interest expense.** 17 of the 225 records lack it and all are T4 extraction gaps; 15 of
  them are in Tier A. They are the reason the Tier A sample falls from 156 to 141.
* **Parent-attributable net profit.** 2 of the 225 records lack it; one is in Tier A
  (603099/2022) and accounts for the last step from 141 to 140.

Across the 225 usable records, 206 have all five components of the decomposition available
and 19 do not: 17 lack interest expense and 2 lack parent-attributable net profit
(`data/rq2_decomp.csv`, column `complete`). The sample flow is in
`data/h2_sample_flow.csv`:

| Step | Rule | Records | Firms |
|---|---|---:|---:|
| S0 | Panel, 2015–2024, 24 firms × 10 years | 226 | 24 |
| S1 | Revenue and parent-attributable net profit available | 225 | 24 |
| S2 | Tier A | 157 | 17 |
| S3 | Tier A with a computable net margin | 156 | 17 |
| S4 | Net margin, D&A intensity, interest burden and impairment burden available | 141 | 17 |
| S5 | All four deductions plus parent-attributable net profit (complete Tier A) | 140 | 17 |

## Impairment lines counted as zero

The impairment burden adds the two impairment lines of the income statement,
`asset_imp` and `credit_imp`, each in absolute value, with an absent line contributing
zero. The convention follows the classification above: an absent `credit_imp` is mostly T1
(the separate credit impairment line did not exist before the 2019 reporting year) and an
absent `asset_imp` is mostly T2 (a zero balance). Within the 140 estimation records, 60 have
one of the two lines absent (47 `credit_imp`, 13 `asset_imp`) and none has both absent; over
the 225 records with a computable net margin the count is 96 (81 `credit_imp`, 15
`asset_imp`). The convention is visible in `code/estimation/stage2_supplement.py`
(`asset_imp.abs().fillna(0) + credit_imp.abs().fillna(0)`) and is the one behind the
`impair` column of `rq2_decomp.csv` and `h2_panel.csv`; `checks/verify_numbers_v2.py`
recomputes the ratio from `fin_panel_clean.csv` and confirms both columns against it. Section
5.4 of the manuscript describes the complete-case rule and states that the frequently missing
balance sheet items did not constrain the ratios; the treatment of the two impairment lines
as zero is an additional convention of the impairment ratio rather than of the sample rule.

## Complete-case rule

No value is imputed for a missing component: a record missing interest expense or
parent-attributable net profit leaves the sample. The estimates therefore describe the 140
complete Tier A firm-years and do not extend to the 24 firms. Missingness is non-random,
concentrated in debt and interest items, which is why the paper reports the interest burden
as the least stable of the three associations.

A zero-fill sensitivity from the earlier working paper (setting T1 and T2 items to zero,
n = 115 → 132, baseline R² 0.645 → 0.508) is **not** part of this version. Its output,
`data/h2_miss_sensitivity.csv`, is retained from the v1.6 repository for the record; no v2
script reads it and no v2 table reports it.
