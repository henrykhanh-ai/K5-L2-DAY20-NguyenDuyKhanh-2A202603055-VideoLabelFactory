#!/usr/bin/env python3
"""Compare an annotator export with team-gold and apply the QC decision rules."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from cvat_video import compare_annotations, format_metrics, infer_frame_count, load_annotation


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotator", type=Path)
    parser.add_argument("team_gold", type=Path)
    parser.add_argument("--qc", type=Path, required=True, help="QC CSV with a severity column")
    parser.add_argument("--frames", type=int)
    parser.add_argument("--sample-count", type=int, required=True)
    parser.add_argument("--unresolved", type=int, default=0, help="Unresolved guideline cases")
    args = parser.parse_args()
    if args.sample_count < 60:
        parser.error("QA sample must contain at least 60 labels; collect more before deciding")
    if args.unresolved < 0:
        parser.error("--unresolved cannot be negative")
    try:
        annotator, gold = load_annotation(args.annotator), load_annotation(args.team_gold)
        frames = infer_frame_count(annotator, gold, override=args.frames)
        metrics = compare_annotations(annotator, gold, frames)
        with args.qc.open(newline="", encoding="utf-8-sig") as stream:
            reader = csv.DictReader(stream)
            if not reader.fieldnames or "severity" not in reader.fieldnames:
                raise ValueError("QC CSV needs a 'severity' column (critical, major, minor, or none)")
            severities = [(row.get("severity") or "").strip().casefold() for row in reader]
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    if len(severities) != args.sample_count:
        parser.error(f"--sample-count is {args.sample_count}, but QC CSV has {len(severities)} rows")
    severe = sum(value in {"critical", "severe"} for value in severities)
    major = sum(value == "major" for value in severities)
    minor = sum(value == "minor" for value in severities)
    unknown = [value for value in severities if value not in {"critical", "severe", "major", "minor", "none", ""}]
    if unknown:
        parser.error(f"Unrecognized severity value(s): {', '.join(sorted(set(unknown)))}")
    major_rate = major / args.sample_count
    decision = "Rework" if severe >= 1 or major_rate > 0.05 else ("Hold" if args.unresolved else "Release")
    print(f"QA sample={args.sample_count}; severe={severe}; major={major} ({major_rate:.1%}); minor={minor}; unresolved={args.unresolved}")
    print(f"Decision: {decision}")
    print("\nAnnotator versus team-gold:")
    print(format_metrics(metrics))
    if decision == "Rework":
        print("Reason: at least one severe error or major-error rate exceeds 5%.")
    elif decision == "Hold":
        print("Reason: unresolved guideline cases remain.")
    else:
        print("Reason: QA thresholds pass and no unresolved cases were reported.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
