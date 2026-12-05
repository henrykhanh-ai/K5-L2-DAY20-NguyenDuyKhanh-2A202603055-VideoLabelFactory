#!/usr/bin/env python3
"""Ho tro QCV-21 (chi doc XML): voi moi track thuoc mau, tim (a) track cung lop bat dau 1-3 frame sau khi no ket thuc
va nam gan (nghi tach ID), (b) track cung lop ket thuc 1-3 frame truoc khi no bat dau o gan (nghi tach ID),
(c) hai track cung lop chong len nhau (IoU box > 0.5 hoac dien tich polygon chong) trong cung frame (nghi trung/gop ID).
Chi la goi y, phai xem anh. python -I scripts_loan/qcv21_check.py SAMPLE_CSV --reviewer Loan"""
import argparse, csv, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_video import load_annotation
from sample_lot_qa import LOT
ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--reviewer"); a = ap.parse_args()
rows = [r for r in csv.DictReader(open(a.csv, encoding="utf-8")) if not a.reviewer or r["reviewer"] == a.reviewer]
def cen(s):
    p = np.array(s.points, float).reshape(-1, 2); return p.mean(0)
def bb(s):
    p = np.array(s.points, float).reshape(-1, 2); return [*p.min(0), *p.max(0)]
def iou(x, y):
    ix = max(0, min(x[2], y[2]) - max(x[0], y[0])); iy = max(0, min(x[3], y[3]) - max(x[1], y[1])); i = ix * iy
    u = (x[2]-x[0])*(x[3]-x[1]) + (y[2]-y[0])*(y[3]-y[1]) - i
    return i / u if u > 0 else 0
for clip in sorted({r["clip"] for r in rows}):
    ann = load_annotation(Path("cvat_export") / LOT[clip])
    T = {t.track_id: (t, [f for f in range(50) if t.at(f)]) for t in ann.tracks}
    mine = sorted({(r["class"], r["track_id"]) for r in rows if r["clip"] == clip}, key=lambda x: (x[0], int(x[1])))
    print(f"== {clip}")
    for cls, tid in mine:
        t, fr = T[tid]; msg = []
        for oid, (o, ofr) in T.items():
            if oid == tid or o.label != cls: continue
            if 0 < ofr[0] - fr[-1] <= 3:
                d = np.linalg.norm(cen(t.at(fr[-1])) - cen(o.at(ofr[0])))
                if cls != "lane" and d < 120: msg.append(f"T{oid} bat dau f{ofr[0]+1} ngay sau khi T{tid} ket thuc f{fr[-1]+1}, cach {d:.0f}px (nghi tach ID)")
                if cls == "lane" and d < 120: msg.append(f"T{oid} noi tiep f{ofr[0]+1} cach {d:.0f}px (nghi tach ID)")
            if 0 < fr[0] - ofr[-1] <= 3:
                d = np.linalg.norm(cen(o.at(ofr[-1])) - cen(t.at(fr[0])))
                if d < 120: msg.append(f"T{oid} ket thuc f{ofr[-1]+1} ngay truoc T{tid} f{fr[0]+1}, cach {d:.0f}px (nghi tach ID)")
            if cls in ("traffic_light", "traffic_sign"):
                ov = [f for f in set(fr) & set(ofr) if iou(bb(t.at(f)), bb(o.at(f))) > 0.5]
                if ov: msg.append(f"T{oid} chong IoU>0.5 voi T{tid} o {len(ov)} frame (f{min(ov)+1}..f{max(ov)+1}) (nghi trung ID)")
        print(f"  T{tid} {cls} f{fr[0]+1}-f{fr[-1]+1}: " + ("; ".join(msg) if msg else "khong co goi y"))
