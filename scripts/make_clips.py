#!/usr/bin/env python3
"""Build and validate Day 20 clips, frames, and contact sheets from sources.csv."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

CONTACT_COLUMNS = 5
CONTACT_ROWS = 4
CONTACT_FRAMES = CONTACT_COLUMNS * CONTACT_ROWS
VIDEO_SUFFIXES = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}
INPUT_COLUMNS = (
    "path", "file", "filename", "video", "video_path", "video_file",
    "file_path", "source_file", "local_file", "local_path",
)
SOURCE_COLUMNS = ("source", "source_url", "source_name", "source_reference", "source_page", "url")
LICENSE_COLUMNS = (
    "license", "licence", "license_url", "license_name", "license_id",
    "license_type", "usage_license", "rights",
)


@dataclass(frozen=True)
class SourceRecord:
    index: int
    path: Path
    source: str
    license: str
    start_seconds: float


def _column(fieldnames: list[str], aliases: tuple[str, ...]) -> str | None:
    normalized = {
        re.sub(r"[^a-z0-9]+", "_", name.casefold()).strip("_"): name
        for name in fieldnames
    }
    return next((normalized[name] for name in aliases if name in normalized), None)


def load_sources(
    csv_path: Path,
    expected_count: int,
    default_start: float,
    require_files: bool,
) -> list[SourceRecord]:
    try:
        with csv_path.open(newline="", encoding="utf-8-sig") as stream:
            reader = csv.DictReader(stream)
            fieldnames = reader.fieldnames or []
            path_column = _column(fieldnames, INPUT_COLUMNS)
            source_column = _column(fieldnames, SOURCE_COLUMNS)
            license_column = _column(fieldnames, LICENSE_COLUMNS)
            missing = [
                description for description, column in (
                    ("video path", path_column),
                    ("source", source_column),
                    ("license", license_column),
                ) if column is None
            ]
            if missing:
                raise ValueError(
                    f"{csv_path}: missing required CSV column(s): {', '.join(missing)}"
                )
            start_column = _column(fieldnames, ("start_seconds", "start_time", "offset_seconds"))
            records = []
            for line_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(f"{csv_path}:{line_number}: unexpected extra CSV column")
                if not any((value or "").strip() for value in row.values()):
                    continue
                raw_path = (row.get(path_column) or "").strip()
                source = (row.get(source_column) or "").strip()
                license_name = (row.get(license_column) or "").strip()
                if not raw_path or not source or not license_name:
                    raise ValueError(
                        f"{csv_path}:{line_number}: video path, source, and license must be non-empty"
                    )
                video_path = Path(raw_path)
                if not video_path.is_absolute():
                    video_path = csv_path.parent / video_path
                video_path = video_path.resolve()
                if video_path.suffix.casefold() not in VIDEO_SUFFIXES:
                    raise ValueError(f"{csv_path}:{line_number}: unsupported video file {raw_path!r}")
                if require_files and not video_path.is_file():
                    raise ValueError(f"{csv_path}:{line_number}: video file not found: {video_path}")
                start_seconds = default_start
                if start_column and (row.get(start_column) or "").strip():
                    try:
                        start_seconds = float(row[start_column])
                    except ValueError as exc:
                        raise ValueError(
                            f"{csv_path}:{line_number}: invalid start time {row[start_column]!r}"
                        ) from exc
                if not math.isfinite(start_seconds) or start_seconds < 0:
                    raise ValueError(
                        f"{csv_path}:{line_number}: start time must be finite and non-negative"
                    )
                records.append(SourceRecord(
                    len(records) + 1, video_path, source, license_name, start_seconds,
                ))
    except OSError as exc:
        raise ValueError(f"Cannot read sources CSV {csv_path}: {exc}") from exc

    if len(records) != expected_count:
        raise ValueError(
            f"Expected exactly {expected_count} source rows in {csv_path}; found {len(records)}"
        )
    return records


def run(command: list[str]) -> str:
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode:
        detail = completed.stderr.strip() or f"Command failed: {command}"
        raise RuntimeError(detail)
    return completed.stdout


def probe(path: Path) -> dict[str, Any]:
    data = json.loads(run([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
        "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate:format=duration",
        "-of", "json", str(path),
    ]))
    streams = data.get("streams", [])
    if not streams:
        raise RuntimeError(f"No video stream found in {path}")
    stream = streams[0]
    return {
        "frames": int(stream.get("nb_read_frames", 0)),
        "width": int(stream.get("width", 0)),
        "height": int(stream.get("height", 0)),
        "frame_rate": stream.get("r_frame_rate", ""),
        "duration": float(data.get("format", {}).get("duration") or 0),
    }


def probe_image_sequence(frames_dir: Path, fps: float) -> list[tuple[int, int]]:
    output = run([
        "ffprobe", "-v", "error", "-f", "image2", "-framerate", f"{fps:g}",
        "-i", str(frames_dir / "frame_%04d.jpg"),
        "-show_entries", "frame=width,height", "-of", "csv=p=0",
    ])
    dimensions = []
    try:
        for line in output.splitlines():
            if not line.strip():
                continue
            values = line.split(",", maxsplit=1)
            if len(values) != 2:
                raise ValueError(f"Expected width,height, got {line!r}")
            dimensions.append((int(values[0]), int(values[1])))
    except ValueError as exc:
        raise RuntimeError(f"Could not parse frame dimensions in {frames_dir}: {exc}") from exc
    return dimensions


def expected_frame_names(frame_count: int) -> list[str]:
    return [f"frame_{index:04d}.jpg" for index in range(frame_count)]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_dataset(
    sources: list[SourceRecord],
    output_dir: Path,
    frame_count: int,
    width: int,
    fps: float,
) -> tuple[list[str], list[str], list[dict[str, Any]]]:
    errors: list[str] = []
    warnings: list[str] = []
    summaries = []
    hashes: dict[str, Path] = {}
    for source in sources:
        clip_name = f"clip_{source.index:02d}"
        video_path = output_dir / f"{clip_name}.mp4"
        frames_dir = output_dir / "frames" / clip_name
        contact_sheet = output_dir / "contact_sheets" / f"{clip_name}.jpg"
        row_errors = []
        video = None
        try:
            video = probe(video_path)
            if video["frames"] != frame_count:
                row_errors.append(
                    f"{video_path}: expected {frame_count} frames, found {video['frames']}"
                )
            if video["width"] != width:
                row_errors.append(
                    f"{video_path}: expected width {width}, found {video['width']}"
                )
        except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
            row_errors.append(f"{video_path}: {exc}")

        frame_paths = sorted(frames_dir.glob("frame_*.jpg"))
        actual_names = [path.name for path in frame_paths]
        expected_names = expected_frame_names(frame_count)
        if actual_names != expected_names:
            row_errors.append(
                f"{frames_dir}: expected ordered names {expected_names[0]}..{expected_names[-1]} "
                f"({frame_count} files), found {len(actual_names)}"
            )
        elif frame_paths:
            try:
                dimensions = probe_image_sequence(frames_dir, fps)
                if len(dimensions) != frame_count:
                    row_errors.append(
                        f"{frames_dir}: expected {frame_count} readable frames, found {len(dimensions)}"
                    )
                for index, (frame_width, frame_height) in enumerate(dimensions):
                    if frame_width != width or frame_height <= 0:
                        frame_name = (
                            expected_names[index] if index < len(expected_names)
                            else f"frame index {index}"
                        )
                        row_errors.append(
                            f"{frames_dir / frame_name}: expected width {width}, "
                            f"found {frame_width}x{frame_height}"
                        )
            except (OSError, RuntimeError) as exc:
                row_errors.append(f"{frames_dir}: {exc}")
        for frame_path in frame_paths:
            try:
                digest = _sha256(frame_path)
            except OSError as exc:
                row_errors.append(f"Cannot hash {frame_path}: {exc}")
                continue
            prior = hashes.get(digest)
            if prior is not None:
                warnings.append(f"Duplicate frame content: {prior} and {frame_path} (SHA-256 {digest})")
            else:
                hashes[digest] = frame_path
        if not contact_sheet.is_file():
            row_errors.append(f"Missing contact sheet: {contact_sheet}")
        if video and video["width"] == width and frame_paths:
            summaries.append({
                "clip": clip_name,
                "video": str(video_path),
                "frames": len(frame_paths),
                "width": video["width"],
                "height": video["height"],
                "contact_sheet": str(contact_sheet),
                "source": source.source,
                "license": source.license,
            })
        errors.extend(row_errors)
    return errors, warnings, summaries


def build_clips(
    sources: list[SourceRecord],
    output_dir: Path,
    frame_count: int,
    fps: float,
    width: int,
    overwrite: bool,
) -> None:
    for source in sources:
        clip_name = f"clip_{source.index:02d}"
        video_path = output_dir / f"{clip_name}.mp4"
        frames_dir = output_dir / "frames" / clip_name
        contact_sheet = output_dir / "contact_sheets" / f"{clip_name}.jpg"
        if not overwrite and (video_path.exists() or frames_dir.exists() or contact_sheet.exists()):
            raise FileExistsError(
                f"Output for {clip_name} already exists; pass --overwrite to replace it"
            )
        input_info = probe(source.path)
        duration = frame_count / fps
        if input_info["duration"] < source.start_seconds + duration:
            raise ValueError(
                f"{source.path}: clip needs {duration:g}s from {source.start_seconds:g}s, "
                f"but source duration is {input_info['duration']:g}s"
            )

        output_dir.mkdir(parents=True, exist_ok=True)
        frames_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "contact_sheets").mkdir(parents=True, exist_ok=True)
        if overwrite:
            for old_frame in frames_dir.glob("frame_*.jpg"):
                old_frame.unlink()
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-y" if overwrite else "-n",
            "-ss", f"{source.start_seconds:g}", "-i", str(source.path),
            "-vf", f"fps={fps:g},scale={width}:-2",
            "-frames:v", str(frame_count), "-an", "-c:v", "libx264",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video_path),
        ])
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-y" if overwrite else "-n", "-i", str(video_path),
            "-map", "0:v:0", "-vsync", "0", "-start_number", "0",
            str(frames_dir / "frame_%04d.jpg"),
        ])
        sample_fps = fps * CONTACT_FRAMES / frame_count
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-y" if overwrite else "-n", "-i", str(video_path),
            "-vf", f"fps={sample_fps:g},scale=320:-2,tile={CONTACT_COLUMNS}x{CONTACT_ROWS}",
            "-frames:v", "1", str(contact_sheet),
        ])
        print(
            f"{source.path.name} -> {video_path.name}: {frame_count} frames, "
            f"{width}px wide; source={source.source}; license={source.license}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, help="CSV with video path, source, and license columns")
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--count", type=int, default=10, help="Expected number of source rows (default: 10)")
    parser.add_argument("--frames", type=int, default=50, help="Frames per clip (default: 50)")
    parser.add_argument("--fps", type=float, default=5.0, help="Output frame rate (default: 5)")
    parser.add_argument("--width", type=int, default=1280, help="Output width (default: 1280)")
    parser.add_argument("--start-seconds", type=float, default=0.0, help="Default start offset; CSV may override per row")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--check-only", action="store_true", help="Validate existing clips, frames, hashes, and contact sheets")
    parser.add_argument("--report", type=Path, help="Write validation summary JSON")
    args = parser.parse_args()
    if (
        min(args.count, args.frames, args.width) <= 0
        or not math.isfinite(args.fps) or args.fps <= 0
        or not math.isfinite(args.start_seconds) or args.start_seconds < 0
    ):
        parser.error("count, frames, fps, width must be positive and start-seconds non-negative")
    if not shutil.which("ffprobe") or (not args.check_only and not shutil.which("ffmpeg")):
        parser.error("ffprobe and (unless --check-only) ffmpeg must be installed and available on PATH")
    try:
        sources = load_sources(
            args.sources, args.count, args.start_seconds, require_files=not args.check_only,
        )
        if not args.check_only:
            build_clips(
                sources, args.output_dir, args.frames, args.fps, args.width, args.overwrite,
            )
        errors, warnings, summaries = validate_dataset(
            sources, args.output_dir, args.frames, args.width, args.fps,
        )
        for warning in warnings:
            print(f"WARNING: {warning}")
        if errors:
            parser.error("\n".join(errors))
        report = {
            "source_rows": len(sources),
            "expected_frames_per_clip": args.frames,
            "expected_width": args.width,
            "contact_sheet_grid": f"{CONTACT_COLUMNS}x{CONTACT_ROWS}",
            "duplicate_frame_warnings": len(warnings),
            "clips": summaries,
        }
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        print("Dataset checks passed; verify source and license claims against their original references.")
    except (OSError, ValueError, RuntimeError, csv.Error, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
