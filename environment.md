# Environment

Versions of the interpreter and libraries used to produce the frozen outputs in `data/`
(checked on the machine that built the package, 2026-12-21).

| Component | Version |
|---|---|
| Python | 3.14.6 |
| pandas | 3.0.5 |
| numpy | 2.5.1 |
| scipy | 1.18.1 |
| statsmodels | 0.15.0 |
| scikit-learn | 1.9.1 |
| matplotlib | 3.11.0 |
| Operating system | Windows 11 (x64) |

## Notes

* `code/rq1_stats.py`, `code/rq3_stats.py` and `checks/verify_numbers_v2.py` use pandas,
  numpy and the standard library only. The scripts in `code/estimation/` additionally use
  scipy and statsmodels (the t distribution and logit).
* No network access is required; every input is a CSV inside this repository.
* Random seeds: 20261112 for the wild cluster bootstrap (999 replications), the
  cross-validation folds and the train/test splits. Re-running the scripts on another
  machine reproduces the same numbers provided the library versions above are used;
  floating-point rounding in the last digit may differ under other versions.
* Console encoding: the scripts write UTF-8. On Windows, set `PYTHONUTF8=1` before running
  them if the console shows garbled characters; this does not affect the output files.
* The scripts in `code/estimation/` write their outputs into `data/` and their run logs
  into `audit/`, which is not part of the deposit. Re-running them overwrites the frozen
  CSVs; copy the repository first if the frozen values are to be kept.
* matplotlib is listed because the figures were drawn from the same environment; the
  figure scripts and the figures themselves are not deposited.
