#!/usr/bin/env python3
"""Kiem edge_cases.csv theo de Lab Day 20: >= 5 ca, loai A/B/C/D, >= 3 form_id.
Chi doc file, khong sua. Dung: python scripts_loan/check_edge_cases.py edge_cases.csv"""
import csv
import re
import sys

COLS = ["id", "clip", "frame", "label", "mo_ta", "quy_tac_hien_hanh", "loai_A_B_C", "de_xuat", "form_id", "nguoi_ghi"]


def main(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames
        rows = [r for r in reader if any((v or "").strip() for v in r.values())]
    problems = []
    if header != COLS:
        problems.append(f"Tieu de cot khac mau: {header}")
    for i, r in enumerate(rows, 2):
        if None in r or None in r.values():
            problems.append(f"Dong {i}: sai so cot")
        if (r.get("loai_A_B_C") or "").strip() not in {"A", "B", "C", "D"}:
            problems.append(f"Dong {i}: loai_A_B_C phai la A/B/C/D, dang la {r.get('loai_A_B_C')!r}")
        for col in ("clip", "frame", "label", "mo_ta", "nguoi_ghi"):
            if not (r.get(col) or "").strip():
                problems.append(f"Dong {i}: thieu {col}")
        fid = (r.get("form_id") or "").strip()
        if fid and not re.match(r"^CR-", fid):
            problems.append(f"Dong {i}: form_id {fid!r} khong bat dau bang CR-")
    forms = {(r.get("form_id") or "").strip() for r in rows if (r.get("form_id") or "").strip()}
    print(f"So ca: {len(rows)} (can >= 5) | so form_id khac nhau: {len(forms)} (can >= 3)")
    if len(rows) < 5:
        problems.append("Chua du 5 ca")
    if len(forms) < 3:
        problems.append("Chua du 3 form_id")
    for p in problems:
        print("FAIL:", p)
    print("PASS" if not problems else f"{len(problems)} van de")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "edge_cases.csv"))
