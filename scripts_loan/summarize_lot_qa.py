#!/usr/bin/env python3
"""Tong hop ket qua QA lo tu qa_results.csv (chi doc). In bang so lieu + uoc luong co trong so theo quy mo clip.
  python -I scripts_loan/summarize_lot_qa.py loan_review/T6d_lot/qa_results.csv > loan_review/T6d_lot/summary_stats.txt"""
import csv, math, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_video import load_annotation
from sample_lot_qa import LOT

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
N = len(rows)
cnt = Counter(r["ket_qua"] for r in rows)
def pct(k, n=N): return f"{k}/{n} = {100*k/n:.2f}%"
print(f"TONG MAU {N}")
for k in ("PASS", "MINOR", "MAJOR", "SEVERE", "MAJOR_CHO_CR", "CHUA_XAC_MINH"):
    print(f"  {k:15s} {pct(cnt[k])}")
sev, maj, cr, unv = cnt["SEVERE"], cnt["MAJOR"], cnt["MAJOR_CHO_CR"], cnt["CHUA_XAC_MINH"]
verified = N - unv
print(f"\nTy le Major doc lap / tong mau: {pct(maj)}  | Wilson95 {[round(100*x,1) for x in wilson(maj,N)]}")
print(f"Ty le Major + Severe: {pct(maj+sev)}")
print(f"Kich ban coach DUYET CR-G03-01 (Major doc lap + Major-cho-CR): {pct(maj+cr)}; + Severe: {pct(maj+cr+sev)}")
print(f"Kich ban coach TU CHOI CR (chi Major doc lap): {pct(maj)}")
print(f"Mau da xac minh (khong tinh chua xac minh): {verified}; Major doc lap tren mau da xac minh: {pct(maj, verified)}")
print(f"Kich ban xau nhat (chua xac minh deu la Major): {pct(maj+cr+unv)}")
print(f"Kich ban tot nhat ve chua xac minh (deu PASS), CR bi tu choi: {pct(maj)}")

pop = {}
for clip, f in LOT.items():
    a = load_annotation(Path("cvat_export") / f)
    pop[clip] = sum(1 for t in a.tracks for fr in range(50) if t.at(fr))
W = sum(pop.values())
print("\nPHAN BO THEO CLIP (mau 9/clip; quan the = so shape co hinh)")
print("clip | quan the | PASS | MAJOR | MAJOR_CHO_CR | SEVERE | CHUA_XM | Major_doclap/9")
wm = wmc = wms = 0.0
for clip in LOT:
    rr = [r for r in rows if r["clip"] == clip]; c = Counter(r["ket_qua"] for r in rr)
    n = len(rr)
    print(f"{clip} | {pop[clip]} | {c['PASS']} | {c['MAJOR']} | {c['MAJOR_CHO_CR']} | {c['SEVERE']} | {c['CHUA_XAC_MINH']} | {c['MAJOR']}/{n}")
    wm += pop[clip] / W * c["MAJOR"] / n; wmc += pop[clip] / W * (c["MAJOR"] + c["MAJOR_CHO_CR"]) / n; wms += pop[clip] / W * c["SEVERE"] / n
print(f"Tong quan the {W} shape. Uoc luong co trong so theo quy mo clip (moi clip lay mau deu 9 shape):")
print(f"  Major doc lap {100*wm:.2f}% | Major + Major-cho-CR {100*wmc:.2f}% | Severe {100*wms:.2f}%  (uoc luong tho; mau chum theo track, khong dung de suy rong cho toan bo dataset)")

print("\nTHEO ANNOTATOR")
byann = defaultdict(list)
for r in rows: byann[r["annotator"].split(" (")[0]].append(r)
for a, rr in sorted(byann.items()):
    c = Counter(r["ket_qua"] for r in rr)
    print(f"{a}: {len(rr)} mau | PASS {c['PASS']} MAJOR {c['MAJOR']} MAJOR_CHO_CR {c['MAJOR_CHO_CR']} SEVERE {c['SEVERE']} CHUA_XM {c['CHUA_XAC_MINH']}")

print("\nTHEO LOP")
for cl in ("lane", "drivable", "traffic_light", "traffic_sign"):
    rr = [r for r in rows if r["class"] == cl]; c = Counter(r["ket_qua"] for r in rr)
    print(f"{cl}: {len(rr)} mau | PASS {c['PASS']} MAJOR {c['MAJOR']} MAJOR_CHO_CR {c['MAJOR_CHO_CR']} SEVERE {c['SEVERE']} CHUA_XM {c['CHUA_XAC_MINH']}")

print("\nTHEO MA LOI (chi shape loi)")
cc = Counter((r["error_code"], r["ket_qua"]) for r in rows if r["ket_qua"] in ("MAJOR", "SEVERE", "MAJOR_CHO_CR"))
for (m, k), v in sorted(cc.items()): print(f"{m} {k}: {v}")

tr = {(r["clip"], r["track_id"]) for r in rows}
bad = {(r["clip"], r["track_id"]) for r in rows if r["ket_qua"] in ("MAJOR", "SEVERE")}
badcr = {(r["clip"], r["track_id"]) for r in rows if r["ket_qua"] == "MAJOR_CHO_CR"} - bad
unvt = {(r["clip"], r["track_id"]) for r in rows if r["ket_qua"] == "CHUA_XAC_MINH"} - bad - badcr
print(f"\nTrack khac nhau trong mau: {len(tr)}; track loi (Major/Severe doc lap): {len(bad)} {sorted(bad)}; them track Major-cho-CR: {len(badcr)} {sorted(badcr)}; track chua xac minh: {len(unvt)} {sorted(unvt)}")
