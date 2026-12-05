#!/usr/bin/env python3
"""Ho tro QCV-22/23/24 theo track (CHI DOC XML): doi thuoc tinh theo frame, nhay hinh hoc > 10 px giua 2 frame ke,
vong doi (frame dau/cuoi, khoang outside), doan occluded. KHONG thay xem anh.
  python -I scripts_loan/qcv_track_check.py SAMPLE_CSV [--reviewer Loan]"""
import argparse, csv, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_video import load_annotation
from sample_lot_qa import LOT

ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--reviewer")
a = ap.parse_args()
rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
seen = set()
for r in rows:
    if a.reviewer and r["reviewer"] != a.reviewer:
        continue
    key = (r["clip"], r["class"], r["track_id"])
    if key in seen:
        continue
    seen.add(key)
    ann = load_annotation(Path("cvat_export") / LOT[r["clip"]])
    tr = next(t for t in ann.tracks if t.track_id == r["track_id"])
    st = [(f, tr.at(f)) for f in range(50)]
    vis = [f for f, s in st if s is not None]
    gaps = [(vis[i] + 1, vis[i + 1] + 1) for i in range(len(vis) - 1) if vis[i + 1] - vis[i] > 1]
    chg = []
    for (f0, s0), (f1, s1) in zip([x for x in st if x[1]], [x for x in st if x[1]][1:]):
        if f1 - f0 == 1:
            for k in set(s0.attributes) | set(s1.attributes):
                if s0.attributes.get(k) != s1.attributes.get(k):
                    chg.append(f"f{f0+1}->f{f1+1} {k}:{s0.attributes.get(k)}->{s1.attributes.get(k)}")
    jumps = []
    for (f0, s0), (f1, s1) in zip([x for x in st if x[1]], [x for x in st if x[1]][1:]):
        if f1 - f0 == 1 and len(s0.points) == len(s1.points):
            d = np.abs(np.array(s0.points) - np.array(s1.points)).reshape(-1, 2)
            m = float(np.linalg.norm(d, axis=1).max())
            if m > 10:
                jumps.append(f"f{f0+1}->f{f1+1}:{m:.0f}px")
    occ = [f + 1 for f, s in st if s and s.occluded]
    print(f"{r['clip'][:6]} T{r['track_id']} {r['class']}: f{vis[0]+1}-f{vis[-1]+1} ({len(vis)} frame) gaps={gaps} occ={occ[:12]}{'...' if len(occ)>12 else ''}")
    print(f"    doi thuoc tinh: {chg or '-'}")
    print(f"    nhay>10px: {jumps[:8] or '-'}{' (+%d)' % (len(jumps)-8) if len(jumps)>8 else ''}")
