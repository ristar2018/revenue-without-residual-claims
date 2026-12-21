# -*- coding: utf-8 -*-
r"""阶段 0 清洁面板重建：data/fin_panel.csv -> data/fin_panel_clean.csv。

两步（与 worklog 中的 F1 / F2 一致，只是把「年报文本层回源」的裁决固化成台账）：

  F1 营业收入：data/stage0_revenue_audit.csv（226 行，每公司-年一行）
       列 revenue_clean / pdf_total_revenue / pdf_source / adjudication
       -> revenue 改为统一口径「合并利润表 营业总收入」，total_revenue 同口径，
          原始值留在 revenue_orig，来源记 rev_source，裁决记 rev_audit_status

  F2 分子与关键科目：data/stage0_numerator_ledger.csv（1130 行 = 226 × 5）
       5 个科目 net_profit / np_parent / int_exp / asset_imp / credit_imp
       -> new_value 为裁决后数值，src 为来源标签（fin / pdf / fin_manual /
          fin_text_confirmed / manual_override / missing），
          逐行标记 num_fix_flag；asset_imp、credit_imp 统一为绝对额（损失金额）

为什么用台账：裁决依据是 300+ 份年报 PDF 的文本层（data/text/*.txt），
年报原文不能再分发，所以把逐格裁决结果落成两张 CSV 随仓库发布，
使 fin_panel_clean.csv 可以在没有年报原文的情况下逐字节复现。

用法：
  python code/build_clean.py            # 重建并与仓库内 data/fin_panel_clean.csv 比对
  python code/build_clean.py --write    # 另外覆盖写回 data/fin_panel_clean.csv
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
