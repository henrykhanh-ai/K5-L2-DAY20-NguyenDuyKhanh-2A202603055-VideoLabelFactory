#!/usr/bin/env python3
"""Ve anh QA cho tung mau (CHI DOC XML + anh; ghi anh ra thu muc ngoai repo).
  python -I scripts_loan/render_lot_samples.py SAMPLE_CSV FRAMES_ROOT OUT_DIR [--ids LOT-S001,LOT-S002]
  python -I scripts_loan/render_lot_samples.py --strip CLIP TRACK_ID F0 F1 FRAMES_ROOT OUT_DIR   (dai frame cua 1 track)
Moi mau: [anh goc cat | overlay cat (shape mau = tim day, shape khac = mong) | toan canh overlay thu nho]."""
import argparse
import csv
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from cvat_video import load_annotation  # noqa: E402
from sample_lot_qa import LOT  # noqa: E402

COL = {"lane": (0, 215, 255), "drivable": (60, 200, 60), "traffic_light": (40, 40, 230), "traffic_sign": (230, 120, 30)}
HI = (255, 0, 255)
_cache = {}


def ann(clip, xml_dir=Path("cvat_export")):
    if clip not in _cache:
        _cache[clip] = load_annotation(xml_dir / LOT[clip])
    return _cache[clip]


def draw(img, clip, f0, target=None, thin=True):
    for st in ann(clip).objects_at(f0):
        hi = target is not None and st.track_id == target
        c = HI if hi else COL.get(st.label, (255, 255, 255))
        th = (1 if st.kind == "polyline" else 2) if hi else 1
        p = np.array(st.points, dtype=float).reshape(-1, 2)
        if st.kind == "box":
            x0, y0, x1, y1 = [int(round(v)) for v in st.points]
            cv2.rectangle(img, (x0, y0), (x1, y1), c, th)
            tx, ty = x0, max(12, y0 - 4)
        else:
            cv2.polylines(img, [p.astype(np.int32)], st.kind == "polygon", c, th)
            tx, ty = int(p[0][0]), int(p[0][1])
        att = ",".join(f"{v}" for v in st.attributes.values())
        if hi and st.kind == "polygon":
            cv2.putText(img, f"#{st.track_id}", (tx, ty), 0, 0.5, c, 1, cv2.LINE_AA)


def target_state(clip, track, f0):
    for st in ann(clip).objects_at(f0):
        if st.track_id == track:
            return st
    return None


def crop_box(st, W=1280, H=720):
    if st.kind == "box":
        x0, y0, x1, y1 = st.points
        w, h = x1 - x0, y1 - y0
        pad = max(40, 0.8 * max(w, h))
        cx0, cy0, cx1, cy1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
        # giu ti le ~ 4:3 toi thieu
        cw, chh = cx1 - cx0, cy1 - cy0
        if cw < chh * 4 / 3:
            d = (chh * 4 / 3 - cw) / 2
            cx0 -= d; cx1 += d
        elif chh < cw * 3 / 4:
            d = (cw * 3 / 4 - chh) / 2
            cy0 -= d; cy1 += d
        cx0, cy0 = max(0, int(cx0)), max(0, int(cy0))
        cx1, cy1 = min(W, int(cx1)), min(H, int(cy1))
        return cx0, cy0, cx1, cy1
    p = np.array(st.points, dtype=float).reshape(-1, 2)
    if st.kind == "polyline":
        x0, y0 = p.min(0) - 40
        x1, y1 = p.max(0) + 40
        cw, chh = x1 - x0, y1 - y0
        if cw < chh * 16 / 9:
            d = (chh * 16 / 9 - cw) / 2
            x0 -= d; x1 += d
        else:
            d = (cw * 9 / 16 - chh) / 2
            y0 -= d; y1 += d
        return max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
    return 0, 0, W, H


def label_bar(img, text):
    cv2.rectangle(img, (0, 0), (img.shape[1], 22), (0, 0, 0), -1)
    cv2.putText(img, text, (6, 16), 0, 0.5, (255, 255, 255), 1, cv2.LINE_AA)


def render(clip, track, f0, frames_root, sid="", note=""):
    raw = cv2.imread(str(frames_root / clip / f"{clip}_{f0 + 1:03d}.png"))
    if raw is None:
        raise SystemExit(f"thieu anh {clip} {f0 + 1}")
    ov = raw.copy()
    draw(ov, clip, f0, target=track)
    st = target_state(clip, track, f0)
    x0, y0, x1, y1 = crop_box(st)
    full = st.kind == "polygon"
    th = 450 if full else 420
    def fit(im, h):
        s = h / im.shape[0]
        return cv2.resize(im, (int(im.shape[1] * s), h), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    a = fit(raw[y0:y1, x0:x1].copy(), th)
    b = fit(ov[y0:y1, x0:x1].copy(), th)
    label_bar(a, f"{sid} {clip} f{f0 + 1} RAW crop ({x0},{y0})-({x1},{y1})")
    label_bar(b, f"track {track} {st.label} {st.kind} occ={int(st.occluded)} " + ",".join(f"{k}={v}" for k, v in st.attributes.items()))
    parts = [a, b]
    if not full:
        thumb = fit(ov, 270)
        parts.append(cv2.copyMakeBorder(thumb, 0, th - 270, 0, 0, cv2.BORDER_CONSTANT))
    return np.hstack(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("args", nargs="+")
    ap.add_argument("--ids")
    a = ap.parse_args()
    if a.args[0] == "STRIP":
        _, clip, track, f0, f1, root, out = a.args
        root, out = Path(root), Path(out)
        out.mkdir(parents=True, exist_ok=True)
        tiles = []
        for f in range(int(f0) - 1, int(f1)):
            st = target_state(clip, track, f)
            raw = cv2.imread(str(root / clip / f"{clip}_{f + 1:03d}.png"))
            if st is None:
                continue
            ov = raw.copy()
            draw(ov, clip, f, target=track)
            x0, y0, x1, y1 = crop_box(st)
            t = ov[y0:y1, x0:x1]
            s = 300 / t.shape[0]
            t = cv2.resize(t, (int(t.shape[1] * s), 300), interpolation=cv2.INTER_CUBIC)
            label_bar(t, f"f{f + 1} " + ",".join(st.attributes.values()) + f" occ={int(st.occluded)}")
            tiles.append(t)
        wmax = max(t.shape[1] for t in tiles)
        tiles = [cv2.copyMakeBorder(t, 0, 0, 0, wmax - t.shape[1], cv2.BORDER_CONSTANT) for t in tiles]
        cols = 3
        while len(tiles) % cols:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
        cv2.imwrite(str(out / f"strip_{clip}_T{track}_{f0}-{f1}.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print("ok")
        return
    csv_path, root, out = Path(a.args[0]), Path(a.args[1]), Path(a.args[2])
    out.mkdir(parents=True, exist_ok=True)
    want = set(a.ids.split(",")) if a.ids else None
    for r in csv.DictReader(csv_path.open(encoding="utf-8")):
        if want and r["sample_id"] not in want:
            continue
        im = render(r["clip"], r["track_id"], int(r["frame_0based"]), root, r["sample_id"])
        cv2.imwrite(str(out / f"{r['sample_id']}_{r['clip']}_T{r['track_id']}_f{r['frame_1based']}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("Da ghi", out)


if __name__ == "__main__":
    main()
