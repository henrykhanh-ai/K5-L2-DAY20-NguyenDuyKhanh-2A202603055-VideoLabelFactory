#!/usr/bin/env python3
"""Run iaa_video.py on every pair of annotators and write a summary table.

Example (IAA v1 after round 2, repo naming team_clip05_N4_R2_<Name>.xml):
    python scripts/iaa_all_pairs.py --dir cvat_export --out iaa_v1 \
        --pattern "team_{clip}_R2_{name}.xml" \
        --file Loan=round2_clip05_Loan/team_clip05_N4_Loan_R1_original.xml
By default files are named team_<clip>_<name>.xml in --dir; --file NAME=PATH
overrides the path for one annotator.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import re
import subprocess
import sys
from pathlib import Path

CLASSES = ("drivable", "lane", "traffic_light", "traffic_sign")
DEFAULT_PATTERN = "team_{clip}_{name}.xml"


# No "_" so that pair stems "<a>_<b>" cannot collide for different pairs.
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]*")


def validate_names(names: list[str]) -> None:
    """Names go into output file names, so they must be unique and path-safe."""
    if len(set(names)) != len(names):
        raise ValueError(f"duplicate annotator names: {names}")
    for name in names:
        if not SAFE_NAME.fullmatch(name) or ".." in name:
            raise ValueError(f"unsafe annotator name {name!r} (use letters, digits, . -; no underscore)")


def resolve_path(
    directory: Path,
    pattern: str,
    clip: str,
    name: str,
    overrides: dict[str, Path],
) -> Path:
    """Path of one annotator's file: explicit --file override, else pattern in directory."""
    if name in overrides:
        return overrides[name]
    try:
        filename = pattern.format(clip=clip, name=name)
    except (KeyError, IndexError, ValueError) as exc:
        raise ValueError(f"bad --pattern {pattern!r}: use only {{clip}} and {{name}} ({exc})") from exc
    if Path(filename).name != filename:
        raise ValueError(f"--pattern must produce a file name without folders, got {filename!r}")
    return directory / filename


def validate_metrics(metrics: dict) -> None:
    """Raise ValueError unless every value the summary prints is a finite number.

    mean_polyline_deviation_px may be absent or null (no polylines to compare);
    the summary prints n/a for it.
    """
    def number(value: object) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"not a number: {value!r}")
        if not math.isfinite(value):
            raise ValueError(f"not finite: {value!r}")
        return float(value)

    number(metrics["overall"]["f1"])
    for entry in metrics["per_class"].values():
        number(entry["f1"])
    dev = metrics.get("mean_polyline_deviation_px")
    if dev is not None:
        number(dev)
    disagreements = metrics.get("id_mapping_disagreements")
    if disagreements is not None:
        number(disagreements)


def parse_overrides(items: list[str]) -> dict[str, Path]:
    overrides: dict[str, Path] = {}
    for item in items:
        name, sep, path = item.partition("=")
        if not sep or not name or not path:
            raise ValueError(f"--file expects NAME=PATH, got {item!r}")
        if name in overrides:
            raise ValueError(f"--file given twice for {name!r}")
        overrides[name] = Path(path)
    return overrides


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True, help="Folder with the XML files")
    parser.add_argument("--out", type=Path, required=True, help="Output folder (created)")
    parser.add_argument("--clip", default="clip05_N4")
    parser.add_argument("--names", nargs="+", default=["An", "Khanh", "Loan", "Quan"])
    parser.add_argument("--pattern", default=DEFAULT_PATTERN,
                        help="File name pattern with {clip} and {name} (default: %(default)s)")
    parser.add_argument("--file", action="append", default=[], metavar="NAME=PATH",
                        help="Explicit file for one annotator (repeatable)")
    args = parser.parse_args()
    try:
        overrides = parse_overrides(args.file)
        validate_names(args.names)
        for name in overrides:
            if name not in args.names:
                raise ValueError(f"--file {name}=... is not in --names {args.names}")
        for name in args.names:  # fail early on a bad pattern
            resolve_path(args.dir, args.pattern, args.clip, name, overrides)
    except ValueError as exc:
        parser.error(str(exc))

    script = Path(__file__).with_name("iaa_video.py")
    args.out.mkdir(parents=True, exist_ok=True)
    rows, missing, failed = [], [], []
    for a, b in itertools.combinations(args.names, 2):
        path_a = resolve_path(args.dir, args.pattern, args.clip, a, overrides)
        path_b = resolve_path(args.dir, args.pattern, args.clip, b, overrides)
        if not path_a.exists() or not path_b.exists():
            missing.append(f"{a}-{b}")
            continue
        stem = args.out / f"{a}_{b}"
        result = subprocess.run(
            [sys.executable, str(script), str(path_a), str(path_b),
             "--json", f"{stem}.json", "--report", f"{stem}.md"],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            print(f"{a}-{b}: FAILED\n{result.stderr}", file=sys.stderr)
            failed.append(f"{a}-{b}")
            continue
        Path(f"{stem}.txt").write_text(result.stdout, encoding="utf-8")
        try:
            metrics = json.loads(Path(f"{stem}.json").read_text(encoding="utf-8"))
            validate_metrics(metrics)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f"{a}-{b}: invalid metrics JSON ({exc!r})", file=sys.stderr)
            failed.append(f"{a}-{b}")
            continue
        rows.append((a, b, metrics))

    lines = [
        "| Pair | F1 overall | " + " | ".join(CLASSES) + " | polyline dev (px) | ID disagreements |",
        "|---|---|" + "---|" * len(CLASSES) + "---|---|",
    ]
    for a, b, m in rows:
        per = m["per_class"]
        cells = [f"{per[c]['f1']:.3f}" if c in per else "n/a" for c in CLASSES]
        dev = m.get("mean_polyline_deviation_px")
        lines.append(
            f"| {a} – {b} | {m['overall']['f1']:.3f} | " + " | ".join(cells)
            + f" | {dev:.2f} | {m.get('id_mapping_disagreements', 'n/a')} |"
            if dev is not None else
            f"| {a} – {b} | {m['overall']['f1']:.3f} | " + " | ".join(cells) + " | n/a | n/a |"
        )
    summary = "\n".join(lines) + "\n"
    (args.out / "summary.md").write_text(summary, encoding="utf-8")
    print(summary)
    if missing:
        print("Skipped (missing file): " + ", ".join(missing), file=sys.stderr)
    if failed:
        print("Failed: " + ", ".join(failed), file=sys.stderr)
    return 0 if rows and not missing and not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
