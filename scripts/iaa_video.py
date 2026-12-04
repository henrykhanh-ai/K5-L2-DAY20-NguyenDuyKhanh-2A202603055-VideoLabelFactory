#!/usr/bin/env python3
"""Compare two CVAT video XML exports and report inter-annotator agreement."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cvat_video import compare_annotations, format_metrics, infer_frame_count, jsonable_metrics, load_annotation


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotator_a", type=Path)
    parser.add_argument("annotator_b", type=Path)
    parser.add_argument("--frames", type=int, help="Override clip length in frames")
    parser.add_argument("--iou", type=float, default=0.5, help="Box/polygon IoU threshold (default: 0.5)")
    parser.add_argument("--polyline-px", type=float, default=5.0, help="Polyline match threshold (default: 5)")
    parser.add_argument("--json", type=Path, help="Also write metrics as JSON")
    parser.add_argument("--report", type=Path, help="Write a Markdown report for this comparison")
    args = parser.parse_args()
    try:
        a, b = load_annotation(args.annotator_a), load_annotation(args.annotator_b)
        frames = infer_frame_count(a, b, override=args.frames)
        metrics = compare_annotations(a, b, frames, args.iou, args.polyline_px)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"Frames compared: {frames}")
    print(format_metrics(metrics))
    print("\nNote: ID disagreement and raw attribute transitions are review proxies, not ground-truth switch/flicker labels.")
    if a.unsupported or b.unsupported:
        print(f"Warning: unsupported shapes skipped: A={len(a.unsupported)} B={len(b.unsupported)}")
    if args.json:
        args.json.write_text(json.dumps(jsonable_metrics(metrics), indent=2), encoding="utf-8")
    if args.report:
        args.report.write_text(
            f"# IAA comparison\n\n"
            f"- Frames compared: {frames}\n"
            f"- Annotator A: `{args.annotator_a}`\n"
            f"- Annotator B: `{args.annotator_b}`\n"
            f"- Matching thresholds: IoU ≥ {args.iou:g}; polyline deviation ≤ {args.polyline_px:g} px\n\n"
            f"```\n{format_metrics(metrics)}\n```\n\n"
            "ID mapping disagreements and attribute transitions are review proxies, "
            "not verified ID-switch/flicker counts. Validate them against video context.\n",
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
