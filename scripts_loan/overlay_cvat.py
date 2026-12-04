#!/usr/bin/env python3
"""Ve overlay nhan CVAT video 1.1 len frame (CHI DOC XML + anh, ghi anh ra thu muc rieng).
  python -I scripts_loan/overlay_cvat.py file.xml FRAMES_DIR PREFIX OUT_DIR [--only 1,6,11]
Frame hien thi tinh tu 1 (CVAT UI); XML dung chi so 0. Anh: FRAMES_DIR/PREFIX_%03d.png"""
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from cvat_video import load_annotation  # noqa: E402

COL = {"lane": (0, 215, 255), "drivable": (60, 200, 60), "traffic_light": (40, 40, 230), "traffic_sign": (230, 120, 30)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xml", type=Path)
    ap.add_argument("frames", type=Path)
    ap.add_argument("prefix")
    ap.add_argument("out", type=Path)
    ap.add_argument("--only", help="danh sach frame hien thi (tu 1), vd 1,6,11")
    a = ap.parse_args()
    ann = load_annotation(a.xml)
    a.out.mkdir(parents=True, exist_ok=True)
    n = ann.frame_count or 50
    show = [int(x) for x in a.only.split(",")] if a.only else range(1, n + 1)
    for d in show:
        img = cv2.imread(str(a.frames / f"{a.prefix}_{d:03d}.png"))
        if img is None:
            print("thieu anh", d)
            continue
        for s in ann.objects_at(d - 1):
            c = COL.get(s.label, (255, 255, 255))
            p = np.array(s.points, dtype=float).reshape(-1, 2)
            if s.kind == "box":
                x0, y0, x1, y1 = [int(round(v)) for v in s.points]
                cv2.rectangle(img, (x0, y0), (x1, y1), c, 2)
                tx, ty = x0, max(12, y0 - 4)
            else:
                cv2.polylines(img, [p.astype(np.int32)], s.kind == "polygon", c, 2)
                tx, ty = int(p[0][0]), int(p[0][1])
            att = ",".join(v for v in s.attributes.values())
            cv2.putText(img, f"#{s.track_id} {s.label} {att}"[:42], (tx, ty), 0, 0.45, c, 1, cv2.LINE_AA)
        cv2.putText(img, f"{a.prefix} f{d} (AI-assisted DRAFT)", (10, 24), 0, 0.7, (0, 0, 255), 2)
        cv2.imwrite(str(a.out / f"ov_{a.prefix}_{d:03d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("Da ghi overlay vao", a.out)


if __name__ == "__main__":
    main()
