#!/usr/bin/env python3
"""Run heuristic checks for video tracking and guideline v0 consistency."""

from __future__ import annotations

import argparse
from pathlib import Path

from cvat_video import Annotation, State, load_annotation
from prelabel_video import (
    LABELS, MIN_BOX_HEIGHT_PX, MIN_LANE_LENGTH_PX, OCCLUSION_TOLERANCE_FRAMES,
    polyline_length,
)

CENTER_X = 640.0


def _bottom_x(state: State) -> float:
    vertices = list(zip(state.points[::2], state.points[1::2]))
    return max(vertices, key=lambda point: point[1])[0]


def _shape_center(state: State) -> tuple[float, float]:
    if state.kind == "box":
        return (state.points[0] + state.points[2]) / 2, (state.points[1] + state.points[3]) / 2
    return sum(state.points[::2]) / len(state.points[::2]), sum(state.points[1::2]) / len(state.points[1::2])


def _regular_yellow_flash_frames(track, frame_count: int) -> set[int]:
    states = [track.at(frame) for frame in range(frame_count)]
    flash_frames: set[int] = set()
    frame = 0
    while frame < frame_count:
        state = states[frame]
        if state is None or state.attributes.get("color") not in {"yellow", "off"}:
            frame += 1
            continue
        end = frame
        colors = []
        while (
            end < frame_count
            and states[end] is not None
            and states[end].attributes.get("color") in {"yellow", "off"}
        ):
            colors.append(states[end].attributes["color"])
            end += 1
        if (
            len(colors) >= 4
            and all(colors[index] != colors[index - 1] for index in range(1, len(colors)))
            and colors.count("yellow") >= 2
            and colors.count("off") >= 2
        ):
            flash_frames.update(range(frame, end))
        frame = end
    return flash_frames


def inspect_annotation(
    annotation: Annotation, frame_count: int, jump_px: float = 10.0,
) -> list[tuple[str, str, str]]:
    findings: list[tuple[str, str, str]] = []
    seen_ids: set[str] = set()
    drivable_tracks = []

    def report(code: str, severity: str, message: str) -> None:
        finding = (code, severity, message)
        if finding not in findings:
            findings.append(finding)

    for track in annotation.tracks:
        if track.track_id in seen_ids:
            report("QCV-21", "major", f"Duplicate track ID {track.track_id}")
        seen_ids.add(track.track_id)
        schema = LABELS.get(track.label)
        if schema is None:
            report("QCV-21", "major", f"Track {track.track_id}: unsupported label {track.label!r}")
            continue
        if track.kind != schema["kind"]:
            report(
                "QCV-21", "major",
                f"Track {track.track_id}: {track.label} requires {schema['kind']}, got {track.kind}",
            )
        keyframe_states = [
            state for state in track.keyframes.values() if state is not None
        ]
        visible = sorted(
            (state for state in keyframe_states if not state.occluded),
            key=lambda state: state.frame,
        )
        if not visible:
            # `occluded` also marks partial occlusion, so a track that is
            # occluded on every keyframe may still be partly visible.
            report(
                "QCV-21", "review",
                f"Track {track.track_id}: every keyframe is occluded; verify the "
                "object is fully hidden (partial occlusion keeps occluded=1)",
            )
            visible = sorted(keyframe_states, key=lambda state: state.frame)
            if not visible:
                continue

        if track.label == "drivable":
            drivable_tracks.append(track)

        immutable_values: dict[str, set[str]] = {}
        for state in keyframe_states:
            for name, spec in schema["attributes"].items():
                value = state.attributes.get(name)
                if value is None:
                    report(
                        "QCV-21", "review",
                        f"Track {track.track_id}: missing {name} at frame {state.frame}",
                    )
                    continue
                if value not in spec["values"]:
                    report(
                        "QCV-21", "major",
                        f"Track {track.track_id}: invalid {name}={value!r} at frame {state.frame}",
                    )
                if not spec["mutable"]:
                    immutable_values.setdefault(name, set()).add(value)
            if track.label in {"traffic_light", "traffic_sign"} and state.kind == "box":
                height = state.points[3] - state.points[1]
                if height < MIN_BOX_HEIGHT_PX:
                    report(
                        "QCV-21", "major",
                        f"Track {track.track_id}: box height {height:.1f}px is below {MIN_BOX_HEIGHT_PX}px",
                    )
            if track.label == "lane":
                length = polyline_length(state.points)
                if length < MIN_LANE_LENGTH_PX:
                    report(
                        "QCV-21", "major",
                        f"Track {track.track_id}: lane length {length:.1f}px is below {MIN_LANE_LENGTH_PX}px",
                    )
                if len(state.points) >= 4 and state.points[1] < state.points[-1]:
                    report(
                        "QCV-21", "review",
                        f"Track {track.track_id}: lane vertices may be ordered far-to-near at frame {state.frame}",
                    )
        for name, values in immutable_values.items():
            if len(values) > 1:
                report(
                    "QCV-22", "major",
                    f"Track {track.track_id}: immutable attribute {name} changes across the track",
                )

        expanded = [
            (frame, track.at(frame))
            for frame in range(frame_count)
            if track.at(frame) is not None
        ]
        flash_frames = (
            _regular_yellow_flash_frames(track, frame_count)
            if track.label == "traffic_light" else set()
        )
        for (frame_a, state_a), (frame_b, state_b) in zip(expanded, expanded[1:]):
            if frame_b != frame_a + 1:
                continue
            if state_a.attributes != state_b.attributes:
                changed = {
                    name for name in set(state_a.attributes) | set(state_b.attributes)
                    if state_a.attributes.get(name) != state_b.attributes.get(name)
                }
                is_yellow_flash = (
                    track.label == "traffic_light"
                    and changed == {"color"}
                    and frame_a in flash_frames
                    and frame_b in flash_frames
                )
                if not is_yellow_flash:
                    report(
                        "QCV-22", "review",
                        f"Track {track.track_id}: attributes change at frame {frame_b}; verify event timing",
                    )
            ax, ay = _shape_center(state_a)
            bx, by = _shape_center(state_b)
            distance = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
            if distance > jump_px:
                report(
                    "QCV-23", "review",
                    f"Track {track.track_id}: center/centroid jumps {distance:.1f}px at frame {frame_b}",
                )

        occluded_run = 0
        for frame in range(frame_count):
            state = track.at(frame)
            if state is not None and state.occluded:
                occluded_run += 1
                if occluded_run == OCCLUSION_TOLERANCE_FRAMES + 1:
                    report(
                        "QCV-24", "review",
                        f"Track {track.track_id}: occluded for more than {OCCLUSION_TOLERANCE_FRAMES} "
                        "consecutive frames; if the object is fully hidden, end the track and "
                        "start a new ID (partial occlusion is allowed)",
                    )
            else:
                occluded_run = 0

        outside_frames = [
            frame for frame, state in track.keyframes.items() if state is None
        ]
        last_keyframe = max(track.keyframes, default=-1)
        if (
            last_keyframe < frame_count - 1
            and not outside_frames
            and visible[-1].frame < frame_count - 1
        ):
            report(
                "QCV-24", "review",
                f"Track {track.track_id}: verify whether an outside state is needed after frame {visible[-1].frame}",
            )

    for frame in range(frame_count):
        lanes = [
            state for state in annotation.objects_at(frame)
            if state.label == "lane" and state.kind == "polyline"
        ]
        left = sorted(
            (state for state in lanes if _bottom_x(state) < CENTER_X),
            key=_bottom_x, reverse=True,
        )
        right = sorted(
            (state for state in lanes if _bottom_x(state) >= CENTER_X),
            key=_bottom_x,
        )
        expected = {
            state.track_id: position
            for group, positions in ((left, ("L1", "L2")), (right, ("R1", "R2")))
            for index, state in enumerate(group)
            for position in (positions[index] if index < len(positions) else "other",)
        }
        for state in lanes:
            position = state.attributes.get("position")
            if position and position != expected.get(state.track_id):
                report(
                    "QCV-22", "review",
                    f"Track {state.track_id}: position={position} disagrees with image-center ordering at frame {frame}",
                )

    direct = [
        track for track in drivable_tracks
        if any(state.attributes.get("area_type") == "direct"
               for state in track.keyframes.values() if state is not None)
    ]
    if len(direct) > 1:
        report("QCV-21", "major", f"Found {len(direct)} drivable tracks marked direct; expected at most one")
    alternatives = [
        track.track_id for track in drivable_tracks
        if any(state.attributes.get("area_type") == "alternative"
               for state in track.keyframes.values() if state is not None)
    ]
    if len(alternatives) > 2:
        report(
            "QCV-21", "major",
            f"Found {len(alternatives)} alternative drivable tracks; expected at most two total",
        )
    return findings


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
    if args.frames is not None and args.frames < 1:
        parser.error("--frames must be a positive integer")
    frame_count = args.frames or ann.frame_count or max(
        (frame for track in ann.tracks for frame in track.keyframes), default=-1,
    ) + 1
    findings = inspect_annotation(ann, frame_count, args.jump_px)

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
