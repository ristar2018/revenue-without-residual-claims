# -*- coding: utf-8 -*-
"""Patch landing the 2026-11-25 re-check of the compiled dataset (approved by the supervisor):
(1) 600706: three counterparty rows now carry the full disclosed name (the Qujiang New District public-institution asset management centre, Xi'an);
    the short form used in the main text, with its parenthetical renaming note, moves into note (sources: p4 definition, p35/p36 table column)
(2) 000888: 39 pricing entries completed from the cross-reference to the notes into the verbatim formula of the notes narrative
    (protocol A3 L749: read the contract notes and the surrounding narrative; per the last sentence of L749, a narrative that discloses the fee basis is not "not disclosed")
note and parse_flag both keep a trace. Usage: python tools/patch_pricing_notes_20261125.py [--dry-run]
"""
import csv, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "contract_terms_v4.csv")
RAW = os.path.join(ROOT, "data", "raw_pdf")
DRY = "--dry-run" in sys.argv

NAME_BAD = "西安曲江新区社会事业资产管理中心"
NAME_OK = "西安曲江新区事业资产管理中心"
NAME_NOTE = "正文简称：曲江社会事业中心（已更名为：资产管理中心）"
PRICING_NOTE = "pricing 2026-11-25 由本报告附注说明段补编（原记「见附注」）"
FLAG = "+pricing_notes_resolved_20261125"

STOP_KEYS = ("本公司委托管理/出包情况表", "委托管理/出包情况表", "关联租赁情况", "（3）关联租赁")


def norm(s: str) -> str:
    s = s.replace("\n", "").replace("\r", "")
    s = re.sub(r" {2,}", " ", s)
    return s.strip()


def explain_segments(pdf_path: str):
    """Return a list of (seq, seg); seg is the three verbatim texts of the notes narrative in that report."""
    import pymupdf as fitz
    doc = fitz.open(pdf_path)
    hit = None
    for pno in range(doc.page_count):
        t = doc[pno].get_text()
        if "关联托管/承包情况说明" in t:
            hit = pno
            break
    if hit is None:
        doc.close()
        return []
    buf = doc[hit].get_text()
    if hit + 1 < doc.page_count:
        buf += doc[hit + 1].get_text()
    doc.close()
    i = buf.index("关联托管/承包情况说明")
    tail = buf[i:]
    end = len(tail)
    for k in STOP_KEYS:
        j = tail.find(k, 10)
        if j > 0:
            end = min(end, j)
    tail = tail[:end]
    marks = []
    for pat, tag in ((r"成都峨眉山饭店", 1), (r"峨眉山旅业发展有限公司", 2),
                     (r"(?:峨眉山途乐)?(?:旅行社|峨眉山旅行社)有限公司|峨眉山旅行社", 3)):
        m = re.search(pat, tail)
        if m:
            pos = m.start()
            # back off to the numbering prefix (enumerated marker), so the verbatim text keeps its number
            window = tail[max(0, pos - 30): pos]
            cands = list(re.finditer(r"（\d）|\d）|[①②③]|备注\s*\d\s*[：:]", window))
            if cands and len(window[cands[-1].end():]) <= 6:
                pos = max(0, pos - 30) + cands[-1].start()
            marks.append((pos, tag))
    marks.sort()
    segs = []
    for idx, (pos, tag) in enumerate(marks):
        stop = marks[idx + 1][0] if idx + 1 < len(marks) else len(tail)
        segs.append((tag, norm(tail[pos:stop])))
    return segs


def pick(tag: int, segs):
    for t, s in segs:
        if t == tag:
            return s
    return ""


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    cols = list(rows[0].keys())
    n_name = n_price = 0
    cache = {}

    for r in rows:
        # (1) 600706 name
        if r["code"] == "600706" and NAME_BAD in r["counterparty"]:
            old = r["counterparty"]
            moved = ""
            m = re.search(r"（已更名为[^）]*）", old)
            if m:
                moved = m.group(0)
            r["counterparty"] = NAME_OK
            add = NAME_NOTE + ("；原编码名后缀「" + moved + "」移入备注" if moved else "")
            if NAME_NOTE not in r["note"]:
                r["note"] = (r["note"] + "；" + add).strip("；")
            r["parse_flag"] = (r["parse_flag"] + "+counterparty_name_fixed_20261125").lstrip("+")
            n_name += 1
            print(f"[name] {r['year']}{r['kind']} p{r['page']}r{r['rec']}: {old[:34]}... -> {NAME_OK}")

        # (2) 000888 pricing completion
        if r["code"] == "000888" and r["pricing"].strip() == "见附注":
            key = f"{r['year']}{r['kind']}"
            if key not in cache:
                pdf = os.path.join(RAW, f"000888_{key}.pdf")
                cache[key] = explain_segments(pdf) if os.path.exists(pdf) else []
            cp = r["counterparty"]
            tag = 1 if "成都峨眉山饭店" in cp else 2 if "旅业" in cp else 3 if "旅行社" in cp else 0
            seg = pick(tag, cache[key]) if tag else ""
            if seg:
                r["pricing"] = seg
                if PRICING_NOTE not in r["note"]:
                    r["note"] = (r["note"] + "；" + PRICING_NOTE).strip("；")
                if FLAG not in r["parse_flag"]:
                    r["parse_flag"] = r["parse_flag"] + FLAG
                n_price += 1
                print(f"[pricing] {key} p{r['page']}r{r['rec']} #{tag}: {seg[:66]}...")
            else:
                print(f"[MISS] {key} p{r['page']}r{r['rec']} cp={cp} -- no match, value left unchanged", file=sys.stderr)

    print(f"\n== summary == name fixes {n_name}; pricing completions {n_price}; total rows {len(rows)}")
    if DRY:
        print("[dry-run] nothing written")
        return
    with open(SRC, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"[done] -> {SRC}")


if __name__ == "__main__":
    main()
