#!/usr/bin/env python3
"""Lay mau QA phan tang cho TOAN LO (7 clip) -- chi DOC XML, khong sua, khong xem nhan dung/sai.

  python -I scripts_loan/sample_lot_qa.py --seed 20 --per-clip 9 --out loan_review/T6d_lot/sample_list_seed20.csv

Thuat toan (xac dinh, tai lap duoc bang cung seed + cung XML):
 1. Quan the = moi (clip, track, frame) co hinh (khong outside), noi suy keyframe cua CVAT tinh la co hinh.
    Frame 0-indexed trong XML, ghi them frame_1based (= so thu tu anh *_001.png).
 2. Moi clip lay dung per_clip shape. Tang = lop (lane/drivable/traffic_light/traffic_sign).
    Moi lop co mat trong clip duoc >= 1 shape; phan con lai chia theo SO TRACK cua lop (largest remainder,
    hoa -> thu tu ten lop), de lop nhieu track khong bi nuot boi drivable (1 track x 50 frame).
 3. Trong lop: duyet track theo thu tu xao tron (random.Random(seed)); moi track toi da MAX_PER_TRACK shape;
    uu tien track chua duoc lay truoc (vong 1 moi track 1 shape, vong 2 moi track tiep...).
 4. Frame: chia 50 frame thanh 3 phan (0-16, 17-33, 34-49); chon phan co it shape nhat trong clip (hoa -> ngau nhien),
    roi frame ngau nhien trong phan do ma track co hinh va chua bi lay.
 5. Kich ban khong dung bat ky thong tin dung/sai cua nhan. Sap xep dau ra: clip, lop, track, frame.
Neu clip khong du per_clip shape hop le: dung het va ghi ro (khong xay ra voi lo hien tai)."""
import argparse
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from cvat_video import load_annotation  # noqa: E402

MAX_PER_TRACK = 3
NFRAMES = 50
LOT = {  # clip -> (xml, nguoi gan R1, ghi chu phien ban)
    "clip01_C01": "team_clip01_C01_An.xml",
    "clip02_C07": "team_clip02_C07_Loan.xml",
    "clip03_C03": "team_clip03_C03_Quan.xml",
    "clip04_N2": "team_clip04_N2_An.xml",
    "clip05_N4": "team_clip05_N4_gold.xml",
    "clip06_N6": "team_clip06_N6_Loan_v1guideline.xml",
    "clip07_N5": "team_clip07_N5_Khanh.xml",
}
ANNOTATOR = {"clip01_C01": "An", "clip02_C07": "Loan", "clip03_C03": "Quan", "clip04_N2": "An",
             "clip05_N4": "An (gold, nen R2 Khanh)", "clip06_N6": "Loan", "clip07_N5": "Khanh"}
COLS = ["sample_id", "clip", "xml_file", "annotator", "class", "track_id", "frame_1based", "frame_0based",
        "third", "kind", "attributes", "occluded", "image_file", "reviewer",
        "ket_qua", "error_code", "severity", "evidence_note"]


def third(f):
    return min(2, f * 3 // NFRAMES)


def allocate(tracks_by_class, shapes_by_class, n):
    classes = sorted(c for c in shapes_by_class if shapes_by_class[c])
    alloc = {c: 1 for c in classes}
    rest = n - sum(alloc.values())
    tot = sum(len(tracks_by_class[c]) for c in classes)
    quota = {c: rest * len(tracks_by_class[c]) / tot for c in classes}
    for c in classes:
        alloc[c] += int(quota[c])
    left = n - sum(alloc.values())
    for c in sorted(classes, key=lambda c: (-(quota[c] - int(quota[c])), c))[:left]:
        alloc[c] += 1
    for c in classes:  # khong vuot so shape thuc co / tran MAX_PER_TRACK
        cap = min(len(shapes_by_class[c]), MAX_PER_TRACK * len(tracks_by_class[c]))
        alloc[c] = min(alloc[c], cap)
    return alloc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--per-clip", type=int, default=9)
    ap.add_argument("--xml-dir", type=Path, default=Path("cvat_export"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--exclude", nargs="*", default=[], help="clip bo khoi mau (vd clip05_N4)")
    ap.add_argument("--id-prefix", default="LOT-S")
    ap.add_argument("--an-clips", nargs="*", default=[], help="clip giao An QA; con lai giao Loan")
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    rows, summary = [], []
    for clip in sorted(c for c in LOT if c not in a.exclude):
        ann = load_annotation(a.xml_dir / LOT[clip])
        shapes = defaultdict(lambda: defaultdict(list))  # class -> track -> [State]
        for tr in ann.tracks:
            for f in range(NFRAMES):
                st = tr.at(f)
                if st is not None:
                    shapes[tr.label][tr.track_id].append(st)
        tracks_by_class = {c: sorted(d, key=int) for c, d in shapes.items()}
        shapes_by_class = {c: [s for t in d.values() for s in t] for c, d in shapes.items()}
        alloc = allocate(tracks_by_class, shapes_by_class, a.per_clip)
        used_third = Counter()
        picked = []
        for cls in sorted(alloc):
            order = tracks_by_class[cls][:]
            rnd.shuffle(order)
            cnt = Counter()
            taken = set()
            for _ in range(alloc[cls]):
                cand = [t for t in order if cnt[t] < MAX_PER_TRACK and len(shapes[cls][t]) > cnt[t]]
                low = min(cnt[t] for t in cand)
                trk = next(t for t in order if t in cand and cnt[t] == low)
                avail = [s for s in shapes[cls][trk] if (trk, s.frame) not in taken]
                best = min(used_third[third(s.frame)] for s in avail)
                pool = [s for s in avail if used_third[third(s.frame)] == best]
                st = rnd.choice(pool)
                taken.add((trk, st.frame))
                cnt[trk] += 1
                used_third[third(st.frame)] += 1
                picked.append((cls, trk, st))
        picked.sort(key=lambda p: (p[0], int(p[1]), p[2].frame))
        summary.append((clip, sum(len(v) for v in shapes_by_class.values()), len(picked),
                        dict(Counter(p[0] for p in picked)), len({(p[0], p[1]) for p in picked}),
                        sum(len(v) for v in tracks_by_class.values()), dict(used_third)))
        for cls, trk, st in picked:
            attrs = ";".join(f"{k}={v}" for k, v in sorted(st.attributes.items()))
            rows.append({"clip": clip, "xml_file": LOT[clip], "annotator": ANNOTATOR[clip], "class": cls,
                         "track_id": trk, "frame_1based": st.frame + 1, "frame_0based": st.frame,
                         "third": third(st.frame) + 1, "kind": st.kind, "attributes": attrs,
                         "occluded": int(st.occluded), "image_file": f"{clip}_{st.frame + 1:03d}.png"})
    for i, r in enumerate(rows, 1):
        r["sample_id"] = f"{a.id_prefix}{i:03d}"
        r["reviewer"] = "An" if r["clip"] in a.an_clips else "Loan"
        for k in ("ket_qua", "error_code", "severity", "evidence_note"):
            r[k] = ""
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"seed={a.seed}  tong mau={len(rows)}  sha256({a.out.name})={hashlib.sha256(a.out.read_bytes()).hexdigest()[:16]}")
    for clip, pop, n, byc, ntr, trk_total, thirds in summary:
        print(f"{clip}: quan the {pop} shape, mau {n}, lop {byc}, track mau {ntr}/{trk_total}, phan frame {thirds}")


if __name__ == "__main__":
    main()
