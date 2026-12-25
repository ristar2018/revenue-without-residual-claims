# -*- coding: utf-8 -*-
r"""Stage 0: rebuild the clean panel, data/fin_panel.csv -> data/fin_panel_clean.csv.

Two steps (the F1 / F2 passes recorded in the worklog, with the "re-source to the annual-report text layer" adjudication frozen into two ledgers):

  F1 operating revenue: data/stage0_revenue_audit.csv (226 rows, one per firm-year)
       columns revenue_clean / pdf_total_revenue / pdf_source / adjudication
       -> revenue is restated on a uniform basis (consolidated income statement, total operating revenue); total_revenue uses the same basis,
          the raw value stays in revenue_orig, the source in rev_source, the adjudication in rev_audit_status

  F2 numerator and key line items: data/stage0_numerator_ledger.csv (1130 rows = 226 x 5)
       5 items: net_profit / np_parent / int_exp / asset_imp / credit_imp
       -> new_value is the adjudicated figure, src is the source tag (fin / pdf / fin_manual /
          fin_text_confirmed / manual_override / missing），
          every row carries num_fix_flag; asset_imp and credit_imp are stored as absolute amounts (loss magnitudes)

Why ledgers: the adjudication rests on the text layer of 300+ annual-report PDFs (data/text/*.txt).
The reports themselves cannot be redistributed, so the cell-by-cell adjudication is published
as two CSVs with the repository, so that fin_panel_clean.csv can be reproduced byte for byte without them.

Usage:
  python code/build_clean.py            # rebuild and compare with the shipped data/fin_panel_clean.csv
  python code/build_clean.py --write    # also overwrite data/fin_panel_clean.csv
"""
import os
import sys

import numpy as np
import pandas as pd

ITEMS = ["net_profit", "np_parent", "int_exp", "asset_imp", "credit_imp"]


def data_root():
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (here, os.path.dirname(here), os.path.dirname(os.path.dirname(here))):
        if os.path.isdir(os.path.join(cand, "data")):
            return cand
    raise SystemExit("cannot locate data/ directory")


def build(root):
    d = os.path.join(root, "data")
    fin = pd.read_csv(os.path.join(d, "fin_panel.csv"), dtype={"code": str})
    fin["year"] = fin["year"].astype(int)

    rev = pd.read_csv(os.path.join(d, "stage0_revenue_audit.csv"), dtype={"code": str})
    rev["year"] = rev["year"].astype(int)
    assert len(rev) == len(fin) == 226
    assert list(zip(rev["code"], rev["year"])) == list(zip(fin["code"], fin["year"]))

    c = fin.copy()
    c["revenue_orig"] = c["revenue"]
    c["revenue"] = rev["revenue_clean"].values
    c["total_revenue"] = np.where(rev["pdf_total_revenue"].notna().values,
                                  rev["pdf_total_revenue"].values, c["revenue"].values)
    c["rev_source"] = rev["pdf_source"].values
    c["rev_audit_status"] = rev["adjudication"].values

    led = pd.read_csv(os.path.join(d, "stage0_numerator_ledger.csv"), dtype={"code": str})
    led["year"] = led["year"].astype(int)
    assert len(led) == 226 * 5
    idx = led.set_index(["code", "year", "item"])

    srcs = {f"{it}_src": [] for it in ITEMS}
    flags = []
    for i in range(len(c)):
        code = c.at[i, "code"]
        year = int(c.at[i, "year"])
        row_flags = []
        for it in ITEMS:
            a = idx.loc[(code, year, it)]
            new = a["new_value"]
            c.at[i, it] = np.nan if pd.isna(new) else float(new)
            srcs[f"{it}_src"].append(a["src"])
            if isinstance(a["flag"], str) and a["flag"]:
                row_flags.append(a["flag"])
        flags.append(",".join(row_flags))
    for k, v in srcs.items():
        c[k] = v
    c["num_fix_flag"] = flags
    return c


def main():
    root = data_root()
    out = build(root)
    target = os.path.join(root, "data", "fin_panel_clean.csv")
    buf = out.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    old = open(target, "rb").read() if os.path.exists(target) else b""
    same = buf == old
    print(f"rebuilt rows={len(out)} cols={len(out.columns)} bytes={len(buf)}")
    print("[PASS] byte-identical to data/fin_panel_clean.csv" if same
          else "[FAIL] rebuilt panel differs from data/fin_panel_clean.csv")
    if "--write" in sys.argv and not same:
        open(target, "wb").write(buf)
        print("written:", target)
    if not same:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
