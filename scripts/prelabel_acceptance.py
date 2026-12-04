#!/usr/bin/env python3
"""Compare pre-label and corrected CVAT exports at track level."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from cvat_video import (
    box_iou, infer_frame_count, load_annotation, polygon_iou,
    polyline_deviation,
)


def track_similarity(pre, final, frames: int) -> float:
    scores = []
    for frame in range(frames):
        before, after = pre.at(frame), final.at(frame)
        if before is None or after is None:
            continue
        if before.kind == after.kind == "box":
            scores.append(box_iou(before.points, after.points))
        elif before.kind == after.kind == "polygon":
            scores.append(polygon_iou(before.points, after.points))
        elif before.kind == after.kind == "polyline":
            deviation = polyline_deviation(before.points, after.points)
            if deviation is not None:
                scores.append(1.0 / (1.0 + deviation))
    return sum(scores) / len(scores) if scores else 0.0


def materially_changed(pre, final, frames: int, threshold: float) -> bool:
    compared = 0
    changed = False
    for frame in range(frames):
        a, b = pre.at(frame), final.at(frame)
        if a is None and b is None:
            continue
        if a is None or b is None:
            changed = True
            continue
        compared += 1
        if a.label != b.label or a.attributes != b.attributes or a.kind != b.kind:
            changed = True
        elif a.kind == "box":
            from cvat_video import box_iou
            changed |= box_iou(a.points, b.points) < threshold
        elif a.kind == "polygon":
            from cvat_video import polygon_iou
            changed |= polygon_iou(a.points, b.points) < threshold
        else:
            from cvat_video import polyline_deviation
            deviation = polyline_deviation(a.points, b.points)
            changed |= deviation is None or deviation > 5.0
    return changed or compared == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prelabel", type=Path)
    parser.add_argument("corrected", type=Path)
    parser.add_argument("--frames", type=int, help="Override clip length in frames")
    parser.add_argument("--match-iou", type=float, default=0.5)
    parser.add_argument(
        "--no-id-match", action="store_true",
        help="Pair tracks by label and similarity only (use when CVAT renumbered track IDs)",
    )
    parser.add_argument("--output", type=Path, help="Write per-track CSV")
    args = parser.parse_args()
    try:
        before, after = load_annotation(args.prelabel), load_annotation(args.corrected)
        frames = infer_frame_count(before, after, override=args.frames)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    candidates = []
    for old in before.tracks:
        for new in after.tracks:
            same_id = (not args.no_id_match) and old.track_id == new.track_id
            if old.label != new.label and not same_id:
                continue
            similarity = track_similarity(old, new, frames)
            same_shape = old.kind == new.kind
            threshold = 1 / 6 if old.kind == new.kind == "polyline" else args.match_iou
            if same_id or (same_shape and similarity >= threshold):
                candidates.append((same_id, same_shape, similarity, old, new))
    candidates.sort(key=lambda row: (row[0], row[1], row[2]), reverse=True)
    matched_old, matched_new, rows = set(), set(), []
    for _, _, similarity, old, new in candidates:
        if old.track_id in matched_old or new.track_id in matched_new:
            continue
        matched_old.add(old.track_id)
        matched_new.add(new.track_id)
        edited = materially_changed(old, new, frames, args.match_iou)
        rows.append({
            "status": "edit" if edited else "accept",
            "prelabel_track_id": old.track_id,
            "corrected_track_id": new.track_id,
            "label": old.label,
            "similarity": f"{similarity:.4f}",
        })
    rows.extend({
        "status": "delete", "prelabel_track_id": track.track_id,
        "corrected_track_id": "", "label": track.label, "similarity": "0",
    } for track in before.tracks if track.track_id not in matched_old)
    rows.extend({
        "status": "missed", "prelabel_track_id": "",
        "corrected_track_id": track.track_id, "label": track.label, "similarity": "0",
    } for track in after.tracks if track.track_id not in matched_new)
    counts = {name: sum(row["status"] == name for row in rows) for name in ("accept", "edit", "delete", "missed")}
    print(f"Tracks: accept={counts['accept']} edit={counts['edit']} delete={counts['delete']} missed={counts['missed']}")
    print(f"Accept rate: {counts['accept'] / len(before.tracks):.1%}" if before.tracks else "Accept rate: n/a (no pre-label tracks)")
    print(f"Edit rate: {counts['edit'] / len(before.tracks):.1%}" if before.tracks else "Edit rate: n/a")
    if args.output:
        with args.output.open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.DictWriter(stream, fieldnames=["status", "prelabel_track_id", "corrected_track_id", "label", "similarity"])
            writer.writeheader()
            writer.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
