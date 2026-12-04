#!/usr/bin/env python3
"""Lay mau ngau nhien co seed >= 60 nhan tu export CVAT video 1.1 de dien Phieu QC 2.
Chi DOC file XML, khong sua. Cac cot loi/severity de TRONG cho nguoi kiem dien sau khi xem hinh.

Vi du:
  python scripts_loan/sample_qc2.py --seed 20 --count 60 --out qc2_sheet.csv \
      c05=cvat_export/team_c05_loan.xml c06=cvat_export/team_c06_loan.xml
Chia mau: lap vong qua cac nhom (clip, lop), moi vong lay 1 nhan ngau nhien tu moi nhom,
nen moi clip va moi lop deu co mat. Mot nhan = (clip, track, frame) co hinh, khong outside."""
import argparse
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from cvat_video import load_annotation, infer_frame_count  # noqa: E402  (doc-only dung chung)

COLS = ["sample_id", "clip", "frame", "track_id", "label", "kind", "attributes", "occluded",
        "error_code", "severity", "evidence_note", "checked_by"]


def population(clip, path):
    ann = load_annotation(path)
    frames = infer_frame_count(ann)
    out = []
    for fr in range(frames):
        for st in ann.objects_at(fr):
            out.append((clip, fr, st))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", help="ten_clip=duong_dan.xml")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--count", type=int, default=60)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.count < 60:
        ap.error("Phieu QC 2 can >= 60 nhan")
    groups = defaultdict(list)
    for item in a.inputs:
        clip, _, p = item.partition("=")
        if not p:
            ap.error(f"Sai dang {item!r}, can ten_clip=duong_dan.xml")
        for c, fr, st in population(clip, p):
            groups[(c, st.label)].append((c, fr, st))
    total = sum(len(v) for v in groups.values())
    if total < a.count:
        ap.error(f"Chi co {total} nhan trong cac file, khong du {a.count}")
    rnd = random.Random(a.seed)
    for v in groups.values():
        rnd.shuffle(v)
    keys = sorted(groups)
    picked = []
    while len(picked) < a.count:
        for k in keys:
            if groups[k] and len(picked) < a.count:
                picked.append(groups[k].pop())
    picked.sort(key=lambda t: (t[0], t[2].label, t[2].track_id, t[1]))
    with a.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for i, (c, fr, st) in enumerate(picked, 1):
            attrs = ";".join(f"{k}={v}" for k, v in sorted(st.attributes.items()))
            w.writerow([f"S{i:03d}", c, fr + 1, st.track_id, st.label, st.kind, attrs,
                        int(st.occluded), "", "", "", ""])
    print(f"Quan the: {total} nhan | lay {len(picked)} | seed={a.seed}")
    print("Theo lop:", dict(Counter(t[2].label for t in picked)))
    print("Theo clip:", dict(Counter(t[0] for t in picked)))
    print(f"Da ghi {a.out}. Cot error_code/severity de trong: xem hinh roi dien (QCV-21..24, QC1-xx, QC2-xx).")


if __name__ == "__main__":
    main()
