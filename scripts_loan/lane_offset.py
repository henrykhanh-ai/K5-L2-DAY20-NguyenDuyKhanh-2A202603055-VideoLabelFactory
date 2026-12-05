#!/usr/bin/env python3
"""Do do lech ngang giua polyline lane va net son gan nhat (ho tro nguoi kiem, KHONG thay xem anh).
  python -I scripts_loan/lane_offset.py SAMPLE_CSV FRAMES_ROOT [--ids ...]
Moi mau lane: tai cac y cach nhau 25 px doc polyline, tim cum pixel son (trang: top-hat sang & bao hoa thap;
vang: hue 15-35, bao hoa >= 70) trong +-35 px; neu vach doi vang thi lay giua hai net gan nhat."""
import argparse, csv, sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_video import load_annotation
from sample_lot_qa import LOT


def clusters(mask, lo, hi):
    out, s = [], None
    for x in range(max(lo, 0), min(hi, len(mask))):
        if mask[x] and s is None:
            s = x
        if (not mask[x]) and s is not None:
            if x - s >= 2:
                out.append((s + x - 1) / 2)
            s = None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("frames"); ap.add_argument("--ids")
    ap.add_argument("--win", type=int, default=35)
    a = ap.parse_args()
    want = set(a.ids.split(",")) if a.ids else None
    for r in csv.DictReader(open(a.csv, encoding="utf-8")):
        if r["class"] != "lane" or (want and r["sample_id"] not in want):
            continue
        clip, trk, f0 = r["clip"], r["track_id"], int(r["frame_0based"])
        ann = load_annotation(Path("cvat_export") / LOT[clip])
        st = [t for t in ann.tracks if t.track_id == trk][0].at(f0)
        P = np.array(st.points).reshape(-1, 2)
        img = cv2.imread(str(Path(a.frames) / clip / f"{clip}_{f0 + 1:03d}.png"))
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        th = g - cv2.blur(g, (41, 41))
        white = (th > 22) & (hsv[:, :, 1] < 70)
        yellow = (hsv[:, :, 0] >= 15) & (hsv[:, :, 0] <= 35) & (hsv[:, :, 1] >= 70) & (hsv[:, :, 2] >= 100)
        use = yellow if "yellow" in r["attributes"] else white
        ys = np.arange(int(P[:, 1].min()) + 2, int(P[:, 1].max()) - 1, 25)
        res = []
        for y in ys:
            x = None
            for i in range(len(P) - 1):
                (x0, y0), (x1, y1) = P[i], P[i + 1]
                if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
                    x = x0 + (x1 - x0) * (y - y0) / (y1 - y0); break
            if x is None:
                continue
            cl = clusters(use[int(y)], int(x) - a.win, int(x) + a.win)
            if not cl:
                res.append((int(y), round(float(x), 1), None)); continue
            if "double" in r["attributes"] and len(cl) >= 2:
                cl.sort(key=lambda c: abs(c - x)); c2 = sorted(cl[:2]); cen = sum(c2) / 2
            else:
                cen = min(cl, key=lambda c: abs(c - x))
            res.append((int(y), round(float(x), 1), round(float(cen - x), 1)))
        found = [d for _, _, d in res if d is not None]
        print(f"{r['sample_id']} {clip} T{trk} f{f0 + 1} [{r['attributes']}] y {int(P[:,1].min())}-{int(P[:,1].max())}: "
              f"paint found {len(found)}/{len(res)}; median|dx|={np.median(np.abs(found)):.1f} max|dx|={np.max(np.abs(found)):.1f}" if found else
              f"{r['sample_id']} {clip} T{trk} f{f0 + 1}: no paint found in {len(res)} rows")
        print("   ", [(y, d) for y, x, d in res if d is not None][:12])


if __name__ == "__main__":
    main()
