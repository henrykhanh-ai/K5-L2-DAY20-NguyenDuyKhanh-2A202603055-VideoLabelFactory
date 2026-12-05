#!/usr/bin/env python3
"""Trich frame tu clip mp4 ra PNG dung quy uoc ten cua nhom: OUT/clipXX_YY/clipXX_YY_001.png (danh so tu 1).
Chi DOC mp4, ghi anh ra thu muc ngoai repo (frames/ da nam trong .gitignore).
  python -I scripts_loan/extract_frames_from_clip.py CLIP.mp4 OUT_DIR [--verify EXISTING_DIR]
--verify: so sanh tung pixel voi anh da co (dung de chung minh phuong phap trich khop anh nhom dang dung)."""
import argparse
from pathlib import Path

import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--verify", type=Path)
    a = ap.parse_args()
    name = a.mp4.stem
    cap = cv2.VideoCapture(str(a.mp4))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"{name}: {n} frame, {cap.get(cv2.CAP_PROP_FPS)} fps, {int(cap.get(3))}x{int(cap.get(4))}")
    d = a.out / name
    d.mkdir(parents=True, exist_ok=True)
    maxdiff = 0.0
    for i in range(n):
        ok, f = cap.read()
        if not ok:
            raise SystemExit(f"doc loi o frame {i}")
        p = d / f"{name}_{i + 1:03d}.png"
        if a.verify:
            g = cv2.imread(str(a.verify / f"{name}_{i + 1:03d}.png"))
            if g is None or g.shape != f.shape:
                raise SystemExit(f"thieu/khac kich thuoc: {p.name}")
            maxdiff = max(maxdiff, float(np.abs(f.astype(int) - g.astype(int)).max()))
        else:
            cv2.imwrite(str(p), f)
    if a.verify:
        print(f"{name}: so khop {n} frame, chenh lech pixel toi da = {maxdiff}")
    else:
        print(f"Da ghi {n} anh vao {d}")


if __name__ == "__main__":
    main()
