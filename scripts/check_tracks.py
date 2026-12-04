#!/usr/bin/env python3
"""Run heuristic checks for video tracking and temporal annotation consistency."""

from __future__ import annotations

import argparse
from pathlib import Path

from cvat_video import load_annotation


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotation", type=Path)
    parser.add_argument("--frames", type=int, help="Video frame count (used for lifecycle checks)")
    parser.add_argument("--jump-px", type=float, default=10.0, help="QCV-23 jump threshold")
    args = parser.parse_args()
    try:
        ann = load_annotation(args.annotation)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    frame_count = args.frames or ann.frame_count
    findings: list[tuple[str, str, str]] = []
    seen_ids: set[str] = set()
    for track in ann.tracks:
        if track.track_id in seen_ids:
            findings.append(("QCV-21", "major", f"Duplicate track ID {track.track_id}"))
        seen_ids.add(track.track_id)
        visible = [
            (frame, state)
            for frame, state in sorted(track.keyframes.items())
            if state is not None
        ]
        if not visible:
            findings.append(("QCV-21", "major", f"Track {track.track_id} has no visible shapes"))
            continue
        length = frame_count or (visible[-1][0] + 1)
        expanded = [
            (frame, track.at(frame))
            for frame in range(length)
            if track.at(frame) is not None
        ]
        for (frame_a, a), (frame_b, b) in zip(expanded, expanded[1:]):
            if frame_b == frame_a + 1 and a.attributes != b.attributes:
                findings.append(("QCV-22", "review", f"Track {track.track_id}: attributes change at frame {frame_b}; verify change is real"))
            if frame_b == frame_a + 1 and a.kind == b.kind:
                if a.kind == "box":
                    ax, ay = (a.points[0] + a.points[2]) / 2, (a.points[1] + a.points[3]) / 2
                    bx, by = (b.points[0] + b.points[2]) / 2, (b.points[1] + b.points[3]) / 2
                else:
                    ax, ay = sum(a.points[::2]) / len(a.points[::2]), sum(a.points[1::2]) / len(a.points[1::2])
                    bx, by = sum(b.points[::2]) / len(b.points[::2]), sum(b.points[1::2]) / len(b.points[1::2])
                distance = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
                if distance > args.jump_px:
                    findings.append(("QCV-23", "review", f"Track {track.track_id}: center/centroid jumps {distance:.1f}px at frame {frame_b}"))
        if frame_count and (visible[0][0] > 0 or visible[-1][0] < frame_count - 1):
            findings.append(("QCV-24", "review", f"Track {track.track_id}: verify entry/exit and occlusion around frames {visible[0][0]}–{visible[-1][0]}"))
        if not any(value is None and frame > visible[-1][0] for frame, value in track.keyframes.items()):
            findings.append(("QCV-24", "review", f"Track {track.track_id}: no explicit outside state after its last visible keyframe"))

    print(f"Tracks checked: {len(ann.tracks)}")
    if not findings:
        print("No heuristic findings.")
    for code, severity, message in findings:
        print(f"{code} [{severity}] {message}")
    if ann.unsupported:
        print(f"Unsupported shapes skipped: {len(ann.unsupported)}")
    print("\nThese are review flags, not automatic proof of annotation errors.")
    return 1 if any(severity == "major" for _, severity, _ in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
