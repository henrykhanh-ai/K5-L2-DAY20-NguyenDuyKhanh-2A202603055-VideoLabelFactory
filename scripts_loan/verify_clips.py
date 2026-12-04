#!/usr/bin/env python3
"""Kiem clip bang OpenCV (chi doc): kich thuoc, fps, so frame, frame trung, frame den/mo.
Tuy chon --sheet-dir: ghi contact sheet (anh ghep 5x? frame lay mau) ra ngoai repo de xem nhanh.
Dung: python -I scripts_loan/verify_clips.py E:/Day20_data/main7_extract/main7 --sheet-dir E:/Day20_data/contact"""
import argparse
import hashlib
from pathlib import Path

import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--sheet-dir", type=Path)
    a = ap.parse_args()
    total = 0
    print("clip | WxH | fps | frame_header | frame_doc_duoc | trung_lien_tiep | do_net_min")
    for p in sorted(a.folder.glob("*.mp4")):
        cap = cv2.VideoCapture(str(p))
        w, h = int(cap.get(3)), int(cap.get(4))
        fps = cap.get(cv2.CAP_PROP_FPS)
        hdr = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        frames, hashes = [], []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            frames.append(f)
            hashes.append(hashlib.sha256(f.tobytes()).hexdigest())
        cap.release()
        dup = sum(hashes[i] == hashes[i - 1] for i in range(1, len(hashes)))
        sharp = min(cv2.Laplacian(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var() for f in frames)
        total += len(frames)
        print(f"{p.name} | {w}x{h} | {fps:g} | {hdr} | {len(frames)} | {dup} | {sharp:.0f}")
        if a.sheet_dir:
            a.sheet_dir.mkdir(parents=True, exist_ok=True)
            idx = np.linspace(0, len(frames) - 1, 20).astype(int)
            th = [cv2.resize(frames[i], (320, 180)) for i in idx]
            rows = [np.hstack(th[r * 5:(r + 1) * 5]) for r in range(4)]
            cv2.imwrite(str(a.sheet_dir / (p.stem + "_contact.jpg")), np.vstack(rows))
    print("Tong frame:", total)


if __name__ == "__main__":
    main()
