#!/usr/bin/env python3
"""Kiem file export CVAT video 1.1 theo guideline v0 (CHI DOC, khong sua file).
Dung schema configs/labels_v0.json + cac nguong trong guideline. In danh sach frame/track
can nguoi xem lai; day la CO CANH BAO de kiem bang mat, khong phai ket luan loi.

  python -I scripts_loan/check_guideline_v0.py cvat_export/team_c05_loan.xml --frames 50 [--csv ra.csv]
"""
import argparse
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from cvat_video import load_annotation  # noqa: E402

KIND = {"polyline": "polyline", "polygon": "polygon", "rectangle": "box"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xml", type=Path)
    ap.add_argument("--frames", type=int, default=50)
    ap.add_argument("--csv", type=Path, help="ghi danh sach can xem lai ra CSV")
    a = ap.parse_args()
    schema = {l["name"]: l for l in json.loads((ROOT / "configs/labels_v0.json").read_text(encoding="utf-8"))}
    ann = load_annotation(a.xml)
    out = []  # (muc, track, frame1, lop, noi dung)  frame tinh tu 1 cho khop CVAT

    def flag(level, t, f, lab, msg):
        out.append((level, t, "" if f is None else f + 1, lab, msg))

    if ann.frame_count and ann.frame_count != a.frames:
        flag("LOI", "", None, "", f"meta size={ann.frame_count}, mong doi {a.frames}")
    stats = Counter()
    direct_by_frame = Counter()
    for tr in ann.tracks:
        lab = tr.label
        if lab not in schema:
            flag("LOI", tr.track_id, None, lab, "Lop khong thuoc 4 lop cua guideline v0")
            continue
        sc = schema[lab]
        if KIND[sc["type"]] != tr.kind:
            flag("LOI", tr.track_id, None, lab, f"Hinh {tr.kind}, guideline can {sc['type']}")
        allowed = {x["name"]: x for x in sc["attributes"]}
        keys = [f for f, s in tr.keyframes.items() if s is not None]
        stats[lab + "_tracks"] += 1
        stats[lab + "_keyframes"] += len(keys)
        prev = None
        occ = 0
        for f in range(a.frames):
            s = tr.at(f)
            if s is None:
                prev = None
                continue
            stats["labels_total"] += 1
            occ += s.occluded
            for k, v in s.attributes.items():
                if k not in allowed:
                    flag("LOI", tr.track_id, f, lab, f"Thuoc tinh la: {k}")
                elif v not in allowed[k]["values"]:
                    flag("LOI", tr.track_id, f, lab, f"{k}={v!r} ngoai danh sach")
            for k in allowed:
                if k not in s.attributes and f in keys:
                    flag("XEM", tr.track_id, f, lab, f"Thieu thuoc tinh {k}")
            pts = s.points
            if s.kind == "box":
                h = pts[3] - pts[1]
                if h < 8:
                    flag("XEM", tr.track_id, f, lab, f"Box cao {h:.1f}px < 8px: nen outside")
            if s.kind == "polyline":
                xy = list(zip(pts[0::2], pts[1::2]))
                ln = sum(math.dist(p, q) for p, q in zip(xy, xy[1:]))
                if ln < 20:
                    flag("XEM", tr.track_id, f, lab, f"Vach dai {ln:.0f}px < 20px: nen outside")
                if xy[0][1] < xy[-1][1]:
                    flag("XEM", tr.track_id, f, lab, "Thu tu diem xa -> gan (guideline: gan -> xa)")
            if lab == "drivable" and s.attributes.get("area_type") == "direct":
                direct_by_frame[f] += 1
            if prev is not None:
                for k, v in s.attributes.items():
                    pv = prev.attributes.get(k)
                    if pv != v:
                        if k in allowed and not allowed[k]["mutable"]:
                            flag("LOI", tr.track_id, f, lab, f"{k} khong duoc doi theo frame ({pv}->{v})")
                        elif lab == "lane" and k == "position":
                            flag("XEM", tr.track_id, f, lab,
                                 f"position {pv}->{v}: kiem moc x=640 o diem gan day nhat (x={_bottom_x(s):.0f})")
                        else:
                            stats["doi_" + k] += 1
            prev = s
        # den: doi mau 1-2 frame roi tro lai
        if lab == "traffic_light":
            cols = [(f, (tr.at(f).attributes.get("color") if tr.at(f) else None)) for f in range(a.frames)]
            runs = []
            for f, c in cols:
                if c is None:
                    continue
                if runs and runs[-1][0] == c and runs[-1][2] == f - 1:
                    runs[-1][2] = f
                else:
                    runs.append([c, f, f])
            for i in range(1, len(runs) - 1):
                c, s0, e0 = runs[i]
                if e0 - s0 + 1 <= 2 and runs[i - 1][0] == runs[i + 1][0]:
                    flag("XEM", tr.track_id, s0, lab,
                         f"Doi sang {c} chi {e0 - s0 + 1} frame roi tro lai {runs[i - 1][0]} (guideline: giu mau cu)")
        vis = [f for f in range(a.frames) if tr.at(f) is not None]
        if vis and (vis[0] > 0 or vis[-1] < a.frames - 1):
            flag("XEM", tr.track_id, vis[0], lab, f"Track hien frame {vis[0]+1}-{vis[-1]+1}: xac nhan vao/ra anh, che >10 frame hay cat canh")
        if occ:
            stats["occluded_labels"] += occ
    for f in range(a.frames):
        if lab_has_drivable(ann) and direct_by_frame[f] != 1:
            flag("LOI", "", f, "drivable", f"Co {direct_by_frame[f]} track direct (guideline: dung 1)")
    merged = {}
    for lv, t, f, lab, m in out:  # gop thong bao lap lai o nhieu frame
        k = (lv, t, lab, m)
        merged.setdefault(k, []).append(f)
    out = [(k[0], k[1], v[0], k[2], k[3] + (f" (lap o {len(v)} frame, tu frame {v[0]})" if len(v) > 1 else ""))
           for k, v in merged.items()]
    for lv, t, f, lab, m in out:
        print(f"[{lv}] track={t or '-'} frame={f or '-'} {lab}: {m}")
    print("\nThong ke:", dict(stats))
    errs = sum(o[0] == "LOI" for o in out)
    print(f"LOI={errs}  CAN-XEM={len(out) - errs}. Day la canh bao tu dong, can xem hinh de ket luan.")
    if a.csv:
        with a.csv.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["muc", "track", "frame", "lop", "noi_dung"])
            w.writerows(out)
    return 1 if errs else 0


def _bottom_x(s):
    xy = list(zip(s.points[0::2], s.points[1::2]))
    return max(xy, key=lambda p: p[1])[0]


def lab_has_drivable(ann):
    return any(t.label == "drivable" for t in ann.tracks)


if __name__ == "__main__":
    sys.exit(main())
