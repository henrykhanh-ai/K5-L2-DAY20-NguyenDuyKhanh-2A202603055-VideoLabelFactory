#!/usr/bin/env python3
"""Generate video-track pre-labels from Mapillary Mask2Former and optional SAM 2."""

from __future__ import annotations

import argparse
import gc
import json
import re
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cvat_video import hungarian_max

MASK2FORMER_MODEL = "facebook/mask2former-swin-large-mapillary-vistas-semantic"
SAM2_MODEL = "facebook/sam2.1-hiera-large"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp"}

LABELS = {
    "lane": {
        "kind": "polyline",
        "label_type": "polyline",
        "color": "#ffd400",
        "attributes": {
            "position": {"values": ["L1", "R1", "L2", "R2", "other"], "default": "L1", "mutable": True},
            "style": {"values": ["solid", "dashed"], "default": "solid", "mutable": True},
            "color": {"values": ["white", "yellow", "other"], "default": "white", "mutable": False},
            "kind": {"values": ["single", "double"], "default": "single", "mutable": False},
        },
    },
    "drivable": {
        "kind": "polygon",
        "label_type": "polygon",
        "color": "#2ca02c",
        "attributes": {
            "area_type": {"values": ["direct", "alternative"], "default": "direct", "mutable": False},
        },
    },
    "traffic_light": {
        "kind": "box",
        "label_type": "rectangle",
        "color": "#d62728",
        "attributes": {
            "color": {"values": ["red", "yellow", "green", "off", "unknown"], "default": "unknown", "mutable": True},
            "type": {"values": ["vehicle", "pedestrian", "beacon"], "default": "vehicle", "mutable": False},
            "facing": {"values": ["front", "side", "back"], "default": "front", "mutable": False},
        },
    },
    "traffic_sign": {
        "kind": "box",
        "label_type": "rectangle",
        "color": "#1f77b4",
        "attributes": {
            "group": {
                "values": ["prohibitory", "mandatory", "warning", "information", "supplementary", "other"],
                "default": "other", "mutable": False,
            },
            "facing": {"values": ["front", "side", "back"], "default": "front", "mutable": False},
        },
    },
}

MAPILLARY_CLASSES = {
    "lane": {"lane marking - general", "lane marking general"},
    "drivable": {"road", "service lane"},
    "traffic_light": {"traffic light"},
    "traffic_sign": {"traffic sign", "traffic sign (front)", "traffic sign (back)"},
}

OCCLUSION_TOLERANCE_FRAMES = 10
MIN_BOX_HEIGHT_PX = 8
MIN_LANE_LENGTH_PX = 20


@dataclass
class Detection:
    frame: int
    label: str
    kind: str
    mask: Any
    points: tuple[float, ...]
    attributes: dict[str, str]
    track_id: int = 0


@dataclass
class TrackResult:
    track_id: int
    label: str
    kind: str
    states: list[dict[str, Any]] = field(default_factory=list)


def natural_key(path: Path) -> list[Any]:
    return [int(part) if part.isdigit() else part.casefold()
            for part in re.split(r"(\d+)", path.name)]


def load_frames(directory: Path):
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow is required; install requirements-prelabel.txt") from exc
    if not directory.is_dir():
        raise ValueError(f"Frame directory does not exist: {directory}")
    paths = sorted(
        (path for path in directory.iterdir()
         if path.is_file() and path.suffix.casefold() in IMAGE_SUFFIXES),
        key=natural_key,
    )
    if not paths:
        raise ValueError(f"No supported frame images found in {directory}")
    frames = [Image.open(path).convert("RGB") for path in paths]
    size = frames[0].size
    if any(frame.size != size for frame in frames):
        raise ValueError("All input frames must have the same dimensions")
    return frames, paths


def class_ids(id2label: dict[Any, str]) -> dict[str, list[int]]:
    normalized = {
        int(key): " ".join(str(value).casefold().replace("_", " ").split())
        for key, value in id2label.items()
    }
    found = {
        label: [class_id for class_id, name in normalized.items() if name in aliases]
        for label, aliases in MAPILLARY_CLASSES.items()
    }
    missing = [label for label, ids in found.items() if not ids]
    if missing:
        raise ValueError(
            "Model config did not expose expected Mapillary classes: "
            + ", ".join(missing)
        )
    return found


def load_attribute_defaults(config_path: Path | None) -> dict[str, dict[str, str]]:
    defaults = {
        label: {
            name: spec["default"]
            for name, spec in details["attributes"].items()
        }
        for label, details in LABELS.items()
    }
    if config_path is None:
        return defaults
    if not config_path.is_file():
        raise ValueError(f"Label config does not exist: {config_path}")
    data = json.loads(config_path.read_text(encoding="utf-8"))
    raw_labels = data.get("labels", data) if isinstance(data, dict) else data
    if isinstance(raw_labels, list):
        raw_labels = {
            item.get("name"): item for item in raw_labels if isinstance(item, dict)
        }
    if not isinstance(raw_labels, dict):
        raise ValueError("Label config must contain a 'labels' object or list")
    unknown_labels = set(raw_labels) - set(LABELS)
    missing_labels = set(LABELS) - set(raw_labels)
    if unknown_labels or missing_labels:
        raise ValueError(
            f"Label config mismatch; missing={sorted(missing_labels)}, "
            f"unsupported={sorted(unknown_labels)}"
        )
    for label, details in raw_labels.items():
        if not isinstance(details, dict):
            raise ValueError(f"Label config entry {label!r} must be an object")
        if details.get("color") != LABELS[label]["color"]:
            raise ValueError(f"Label config color mismatch for {label}")
        if details.get("type") != LABELS[label]["label_type"]:
            raise ValueError(f"Label config geometry type mismatch for {label}")
        raw_attributes = details.get("attributes", [])
        if isinstance(raw_attributes, list):
            attributes = {
                item.get("name"): item for item in raw_attributes if isinstance(item, dict)
            }
        elif isinstance(raw_attributes, dict):
            attributes = raw_attributes
        else:
            raise ValueError(f"Attributes for {label} must be a list or object")
        expected_attributes = LABELS[label]["attributes"]
        if set(attributes) != set(expected_attributes):
            raise ValueError(
                f"Attribute config mismatch for {label}; "
                f"expected={sorted(expected_attributes)}, actual={sorted(attributes)}"
            )
        for name, spec in attributes.items():
            if not isinstance(spec, dict):
                raise ValueError(f"Attribute {label}.{name} must be an object")
            if not {"default_value", "values", "mutable", "input_type"} <= set(spec):
                raise ValueError(f"Attribute config is incomplete for {label}.{name}")
            value = str(spec["default_value"])
            allowed = spec["values"]
            if isinstance(allowed, str):
                allowed = allowed.splitlines()
            allowed = [str(item) for item in allowed]
            if allowed != expected_attributes[name]["values"]:
                raise ValueError(f"Attribute values mismatch for {label}.{name}")
            if bool(spec["mutable"]) != expected_attributes[name]["mutable"]:
                raise ValueError(f"Attribute mutability mismatch for {label}.{name}")
            if spec["input_type"] != "select":
                raise ValueError(f"Attribute input type must be select for {label}.{name}")
            if value not in allowed:
                raise ValueError(f"Invalid default {label}.{name}={value!r}; expected one of {allowed}")
            defaults[label][name] = value
    return defaults


def _mask_iou(a, b) -> float:
    intersection = int((a & b).sum())
    union = int((a | b).sum())
    return intersection / union if union else 0.0


def associate_tracks(
    detections: list[Detection],
    match_threshold: float,
    frame_indices: list[int] | None = None,
) -> dict[int, TrackResult]:
    tracks: dict[int, TrackResult] = {}
    active: dict[int, Detection] = {}
    next_id = 1
    by_frame: dict[int, list[Detection]] = {}
    for detection in detections:
        by_frame.setdefault(detection.frame, []).append(detection)
    frames = sorted(set(by_frame) | set(frame_indices or []))

    def interpolate_recorded_occlusion(
        track: TrackResult, old: Detection, new: Detection,
    ) -> None:
        if len(old.points) != len(new.points):
            return
        for state in track.states:
            if old.frame < state["frame"] < new.frame and state.get("occluded"):
                ratio = (state["frame"] - old.frame) / (new.frame - old.frame)
                state["points"] = tuple(
                    first + (last - first) * ratio
                    for first, last in zip(old.points, new.points)
                )
                state["attributes"] = dict(old.attributes)

    for frame in frames:
        current = by_frame.get(frame, [])
        previous = [
            detection for detection in active.values()
            if frame - detection.frame - 1 <= OCCLUSION_TOLERANCE_FRAMES
        ]
        scores = [
            [
                _mask_iou(old.mask, new.mask) if old.label == new.label else -1.0
                for new in current
            ]
            for old in previous
        ]
        matched_current: set[int] = set()
        matched_previous: set[int] = set()
        matches = hungarian_max(scores) if previous and current else []
        for old_index, new_index in matches:
            if scores[old_index][new_index] >= match_threshold:
                current[new_index].track_id = previous[old_index].track_id
                matched_current.add(new_index)
                matched_previous.add(old_index)
        matched_ids = {previous[index].track_id for index in matched_previous}
        for track_id, old in list(active.items()):
            track = tracks[track_id]
            if track_id in matched_ids:
                new = current[next(
                    index for index in matched_current
                    if current[index].track_id == track_id
                )]
                interpolate_recorded_occlusion(track, old, new)
                active[track_id] = new
            elif frame - old.frame > OCCLUSION_TOLERANCE_FRAMES:
                track.states.append({
                    "frame": old.frame + OCCLUSION_TOLERANCE_FRAMES + 1,
                    "points": old.points,
                    "attributes": dict(old.attributes),
                    "outside": True,
                })
                del active[track_id]
            else:
                if not any(state["frame"] == frame for state in track.states):
                    track.states.append({
                        "frame": frame,
                        "points": old.points,
                        "attributes": dict(old.attributes),
                        "occluded": True,
                    })

        for index, detection in enumerate(current):
            if index not in matched_current:
                detection.track_id = next_id
                next_id += 1
            track = tracks.setdefault(
                detection.track_id,
                TrackResult(detection.track_id, detection.label, detection.kind),
            )
            track.states.append({
                "frame": detection.frame,
                "points": detection.points,
                "attributes": dict(detection.attributes),
                "mask": detection.mask,
            })
            active[detection.track_id] = detection
    for track in tracks.values():
        track.states.sort(key=lambda state: state["frame"])
    return tracks


def _classify_light_color(image, mask, cv2) -> str:
    import numpy as np

    pixels = np.asarray(image)
    hsv = cv2.cvtColor(pixels, cv2.COLOR_RGB2HSV)
    selected = hsv[mask]
    if len(selected) < 3:
        return "unknown"
    active = selected[(selected[:, 1] >= 70) & (selected[:, 2] >= 90)]
    if len(active) < 3:
        return "off"
    hue = active[:, 0]
    counts = {
        "red": int(((hue <= 10) | (hue >= 160)).sum()),
        "yellow": int(((hue >= 15) & (hue <= 35)).sum()),
        "green": int(((hue >= 36) & (hue <= 95)).sum()),
    }
    color, count = max(counts.items(), key=lambda item: item[1])
    return color if count >= max(3, len(active) * 0.15) else "unknown"


def _stabilize_colors(values: list[str]) -> list[str]:
    stable = list(values)
    index = 0
    while index < len(values):
        end = index + 1
        while end < len(values) and values[end] == values[index]:
            end += 1
        if (
            index > 0 and end < len(values)
            and values[index] not in {"unknown"}
            and values[index - 1] == values[end]
            and end - index <= 2
        ):
            stable[index:end] = [values[index - 1]] * (end - index)
        index = end

    index = 0
    while index < len(values):
        if values[index] not in {"yellow", "off"}:
            index += 1
            continue
        end = index
        while end < len(values) and values[end] in {"yellow", "off"}:
            end += 1
        flash = values[index:end]
        if len(flash) >= 4 and all(
            flash[item] != flash[item - 1] for item in range(1, len(flash))
        ) and flash.count("yellow") >= 2 and flash.count("off") >= 2:
            stable[index:end] = ["yellow"] * len(flash)
        index = end
    return stable


def polyline_length(points: tuple[float, ...]) -> float:
    vertices = list(zip(points[::2], points[1::2]))
    return sum(
        ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        for (x1, y1), (x2, y2) in zip(vertices, vertices[1:])
    )


def geometry_meets_guideline(
    label: str, width: float, height: float, points: tuple[float, ...],
) -> bool:
    if label in {"traffic_light", "traffic_sign"}:
        return height >= MIN_BOX_HEIGHT_PX
    if label == "lane":
        return polyline_length(points) >= MIN_LANE_LENGTH_PX
    return True


def _bottom_x(points: tuple[float, ...]) -> float:
    vertices = list(zip(points[::2], points[1::2]))
    return max(vertices, key=lambda point: point[1])[0]


def assign_lane_positions(detections: list[Detection], frame_width: int) -> None:
    by_frame: dict[int, list[Detection]] = {}
    for detection in detections:
        if detection.label == "lane":
            by_frame.setdefault(detection.frame, []).append(detection)
    center_x = frame_width / 2
    for lanes in by_frame.values():
        left = sorted(
            (item for item in lanes if _bottom_x(item.points) < center_x),
            key=lambda item: _bottom_x(item.points), reverse=True,
        )
        right = sorted(
            (item for item in lanes if _bottom_x(item.points) >= center_x),
            key=lambda item: _bottom_x(item.points),
        )
        for position, lane in zip(("L1", "L2"), left):
            lane.attributes["position"] = position
        for position, lane in zip(("R1", "R2"), right):
            lane.attributes["position"] = position
        for lane in left[2:] + right[2:]:
            lane.attributes["position"] = "other"


def _geometry(mask, label: str, min_area: int, cv2, np):
    count, components, stats, _ = cv2.connectedComponentsWithStats(
        mask.astype("uint8"), connectivity=8,
    )
    results = []
    for component_id in range(1, count):
        area = int(stats[component_id, cv2.CC_STAT_AREA])
        component = components == component_id
        x, y, width, height, _ = (int(value) for value in stats[component_id])
        kind = LABELS[label]["kind"]
        if kind == "box":
            if height < MIN_BOX_HEIGHT_PX:
                continue
            points = (float(x), float(y), float(x + width), float(y + height))
        elif kind == "polygon":
            if area < min_area:
                continue
            contours = cv2.findContours(
                component.astype("uint8"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE,
            )[-2]
            if not contours:
                continue
            contour = max(contours, key=cv2.contourArea)
            epsilon = max(1.0, 0.002 * cv2.arcLength(contour, True))
            polygon = cv2.approxPolyDP(contour, epsilon, True).reshape(-1, 2)
            if len(polygon) < 3:
                continue
            points = tuple(float(value) for xy in polygon for value in xy)
        else:
            rows, columns = np.nonzero(component)
            vertices = []
            for row in np.unique(rows)[::-1]:
                xs = columns[rows == row]
                vertices.append((float(np.median(xs)), float(row)))
            if len(vertices) < 2:
                continue
            step = max(1, len(vertices) // 64)
            all_vertices = vertices
            vertices = all_vertices[::step]
            if vertices[-1] != all_vertices[-1]:
                vertices.append(all_vertices[-1])
            points = tuple(value for xy in vertices for value in xy)
        if not geometry_meets_guideline(label, width, height, points):
            continue
        results.append((component, points))
    return results


def detect_keyframes(
    frames,
    stride: int,
    model_name: str,
    device: str,
    min_area: int,
    defaults: dict[str, dict[str, str]],
    cv2,
    np,
):
    try:
        import torch
        from transformers import AutoImageProcessor, Mask2FormerForUniversalSegmentation
    except ImportError as exc:
        raise RuntimeError(
            "Mask2Former inference needs PyTorch and Transformers. "
            "Install the optional model requirements first."
        ) from exc

    started = time.monotonic()
    dtype = torch.float16 if device.startswith("cuda") else torch.float32
    processor = AutoImageProcessor.from_pretrained(model_name)
    model = Mask2FormerForUniversalSegmentation.from_pretrained(
        model_name, torch_dtype=dtype,
    ).to(device).eval()
    labels = class_ids(model.config.id2label)
    detections: list[Detection] = []
    keyframes = list(range(0, len(frames), stride))
    if keyframes[-1] != len(frames) - 1:
        keyframes.append(len(frames) - 1)

    for frame_index in keyframes:
        image = frames[frame_index]
        inputs = processor(images=image, return_tensors="pt").to(device)
        inputs["pixel_values"] = inputs["pixel_values"].to(dtype)
        with torch.inference_mode():
            output = model(**inputs)
        segmentation = processor.post_process_semantic_segmentation(
            output, target_sizes=[(image.height, image.width)],
        )[0].cpu().numpy()
        for label, ids in labels.items():
            class_mask = np.isin(segmentation, ids)
            for component, points in _geometry(class_mask, label, min_area, cv2, np):
                attributes = dict(defaults[label])
                if label == "traffic_light":
                    attributes["color"] = _classify_light_color(image, component, cv2)
                detections.append(Detection(
                    frame_index, label, LABELS[label]["kind"], component,
                    points, attributes,
                ))
        assign_lane_positions(detections, image.width)
        del inputs, output, segmentation
    return detections, {
        "keyframes": keyframes,
        "model_seconds": round(time.monotonic() - started, 2),
        "class_ids": labels,
    }, model, processor


def propagate_sam2(frames, tracks, model_name: str, device: str, np, batch_size: int | None = None):
    try:
        import torch
        from transformers import Sam2VideoModel, Sam2VideoProcessor
    except ImportError as exc:
        raise RuntimeError(
            "SAM 2.1 video inference needs a Transformers release providing "
            "Sam2VideoModel and Sam2VideoProcessor."
        ) from exc

    if batch_size and len(tracks) > batch_size:
        # Many objects in one SAM session can exhaust VRAM; run objects in groups
        # and free GPU memory between groups. Each object is propagated independently.
        items = list(tracks.items())
        merged: dict[int, dict[int, Any]] = {}
        total_seconds = 0.0
        for start_index in range(0, len(items), batch_size):
            part = dict(items[start_index:start_index + batch_size])
            if not any("mask" in state and not state.get("outside") for track in part.values() for state in track.states):
                continue
            part_masks, part_seconds = propagate_sam2(frames, part, model_name, device, np, None)
            total_seconds += part_seconds
            for frame_idx, frame_masks in part_masks.items():
                merged.setdefault(frame_idx, {}).update(frame_masks)
        return merged, round(total_seconds, 2)

    started = time.monotonic()
    dtype = torch.float16 if device.startswith("cuda") else torch.float32
    processor = Sam2VideoProcessor.from_pretrained(model_name)
    model = Sam2VideoModel.from_pretrained(model_name, torch_dtype=dtype).to(device).eval()
    session = processor.init_video_session(video=frames, inference_device=device, dtype=dtype)
    prompts: dict[int, list[dict[str, Any]]] = {}
    for track in tracks.values():
        for state in track.states:
            if state.get("outside") or "mask" not in state:
                continue
            prompts.setdefault(state["frame"], []).append({
                "track_id": track.track_id, "mask": state["mask"],
            })
    for frame_index in sorted(prompts):
        items = prompts[frame_index]
        object_ids = [item["track_id"] for item in items]
        masks = [item["mask"].astype("bool") for item in items]
        processor.add_inputs_to_inference_session(
            inference_session=session,
            frame_idx=frame_index,
            obj_ids=object_ids,
            input_masks=masks,
        )
        with torch.inference_mode():
            model(inference_session=session, frame_idx=frame_index)

    masks_by_frame: dict[int, dict[int, Any]] = {}
    height, width = frames[0].height, frames[0].width
    with torch.inference_mode():
        for output in model.propagate_in_video_iterator(session):
            masks = processor.post_process_masks(
                [output.pred_masks],
                original_sizes=[[height, width]],
                binarize=True,
            )[0]
            frame_masks = {}
            for index, track_id in enumerate(session.obj_ids):
                frame_masks[int(track_id)] = masks[index].squeeze().cpu().numpy().astype(bool)
            masks_by_frame[int(output.frame_idx)] = frame_masks
    del model, processor, session
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return masks_by_frame, round(time.monotonic() - started, 2)


def _attributes_for_frame(track: TrackResult, frame: int, image, mask, defaults, cv2):
    candidates = [
        state for state in track.states
        if state["frame"] <= frame and not state.get("outside")
    ]
    attributes = dict(candidates[-1]["attributes"] if candidates else defaults[track.label])
    if track.label == "traffic_light":
        attributes["color"] = _classify_light_color(image, mask, cv2)
    return attributes


def _smooth_light_tracks(tracks: dict[int, TrackResult]) -> None:
    for track in tracks.values():
        if track.label != "traffic_light":
            continue
        states = [state for state in track.states if not state.get("outside")]
        colors = _stabilize_colors([state["attributes"]["color"] for state in states])
        for state, color in zip(states, colors):
            state["attributes"]["color"] = color


def build_tracks(
    tracks: dict[int, TrackResult],
    frame_count: int,
    frames,
    defaults,
    cv2,
    np,
    propagated: dict[int, dict[int, Any]] | None = None,
    min_area: int = 20,
) -> dict[int, TrackResult]:
    if propagated is None:
        for track in tracks.values():
            track.states.sort(key=lambda state: state["frame"])
        _smooth_light_tracks(tracks)
        return tracks
    result: dict[int, TrackResult] = {}
    active_output_ids: dict[int, int] = {}
    last_visible: dict[int, int] = {}
    next_id = max(tracks, default=0) + 1

    def append_outside(track_id: int, frame: int) -> None:
        track = result[track_id]
        if any(state["frame"] == frame and state.get("outside") for state in track.states):
            return
        previous = track.states[-1]
        track.states.append({
            "frame": frame,
            "points": previous["points"],
            "attributes": dict(previous["attributes"]),
            "outside": True,
        })

    for frame_index in range(frame_count):
        frame_masks = propagated.get(frame_index, {})
        candidates = []
        for source_id, original in tracks.items():
            mask = frame_masks.get(source_id)
            geometry = _geometry(mask, original.label, min_area, cv2, np) if mask is not None else []
            if geometry:
                component, points = max(geometry, key=lambda row: int(row[0].sum()))
                output_id = active_output_ids.get(source_id)
                if output_id is not None and frame_index - last_visible[source_id] - 1 > OCCLUSION_TOLERANCE_FRAMES:
                    append_outside(output_id, last_visible[source_id] + OCCLUSION_TOLERANCE_FRAMES + 1)
                    del active_output_ids[source_id]
                    output_id = None
                if output_id is None:
                    output_id = source_id if source_id not in result else next_id
                    if output_id == next_id:
                        next_id += 1
                    result[output_id] = TrackResult(output_id, original.label, original.kind)
                    active_output_ids[source_id] = output_id
                attributes = _attributes_for_frame(
                    original, frame_index, frames[frame_index], component, defaults, cv2,
                )
                candidates.append((source_id, output_id, original, component, points, attributes))
            else:
                output_id = active_output_ids.get(source_id)
                if output_id is None:
                    continue
                gap = frame_index - last_visible[source_id]
                track = result[output_id]
                if gap <= OCCLUSION_TOLERANCE_FRAMES:
                    previous = track.states[-1]
                    track.states.append({
                        "frame": frame_index,
                        "points": previous["points"],
                        "attributes": dict(previous["attributes"]),
                        "occluded": True,
                    })
                else:
                    append_outside(
                        output_id, last_visible[source_id] + OCCLUSION_TOLERANCE_FRAMES + 1,
                    )
                    del active_output_ids[source_id]

        lane_detections = [
            Detection(
                frame_index, original.label, original.kind, component,
                points, attributes, output_id,
            )
            for _, output_id, original, component, points, attributes in candidates
            if original.label == "lane"
        ]
        assign_lane_positions(lane_detections, frames[frame_index].width)
        lane_attributes = {item.track_id: item.attributes for item in lane_detections}
        for source_id, output_id, original, component, points, attributes in candidates:
            attributes.update(lane_attributes.get(output_id, {}))
            track = result[output_id]
            prior_frame = last_visible.get(source_id)
            if prior_frame is not None and frame_index - prior_frame > 1:
                previous_state = next(
                    (state for state in reversed(track.states)
                     if state["frame"] == prior_frame and not state.get("outside")),
                    None,
                )
                # Track reopened with a new ID after > N hidden frames: nothing to interpolate.
                for hidden in (track.states if previous_state is not None else []):
                    if prior_frame < hidden["frame"] < frame_index and hidden.get("occluded"):
                        ratio = (hidden["frame"] - prior_frame) / (frame_index - prior_frame)
                        if len(previous_state["points"]) == len(points):
                            hidden["points"] = tuple(
                                first + (last - first) * ratio
                                for first, last in zip(previous_state["points"], points)
                            )
                        hidden["attributes"] = dict(previous_state["attributes"])
            track.states.append({
                "frame": frame_index, "points": points, "attributes": attributes,
            })
            last_visible[source_id] = frame_index

    for track in result.values():
        track.states.sort(key=lambda state: state["frame"])
    _smooth_light_tracks(result)
    return result


def write_cvat_xml(
    path: Path,
    clip_name: str,
    frame_count: int,
    tracks: dict[int, TrackResult],
    frame_size: tuple[int, int],
    defaults: dict[str, dict[str, str]] | None = None,
) -> None:
    if frame_count < 1 or min(frame_size) < 1:
        raise ValueError("CVAT export needs at least one frame with positive dimensions")
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    timestamp = datetime.now(timezone.utc).isoformat(sep=" ")
    for name, value in {
        "id": "0", "name": clip_name, "size": str(frame_count),
        "mode": "interpolation", "start_frame": "0",
        "stop_frame": str(max(0, frame_count - 1)),
        "overlap": "0", "bugtracker": "", "flipped": "False",
        "created": timestamp, "updated": timestamp,
    }.items():
        ET.SubElement(task, name).text = value
    labels_node = ET.SubElement(task, "labels")
    for label, details in LABELS.items():
        label_node = ET.SubElement(labels_node, "label")
        ET.SubElement(label_node, "name").text = label
        ET.SubElement(label_node, "color").text = details["color"]
        ET.SubElement(label_node, "type").text = details["label_type"]
        attributes_node = ET.SubElement(label_node, "attributes")
        for name, spec in details["attributes"].items():
            attribute = ET.SubElement(attributes_node, "attribute")
            ET.SubElement(attribute, "name").text = name
            ET.SubElement(attribute, "mutable").text = str(spec["mutable"]).lower()
            ET.SubElement(attribute, "input_type").text = "select"
            default = (defaults or {}).get(label, {}).get(name, spec["default"])
            ET.SubElement(attribute, "default_value").text = default
            ET.SubElement(attribute, "values").text = "\n".join(spec["values"])
    segments = ET.SubElement(task, "segments")
    segment = ET.SubElement(segments, "segment")
    for name, value in {
        "id": "0", "start": "0", "stop": str(frame_count - 1), "url": "",
    }.items():
        ET.SubElement(segment, name).text = value
    owner = ET.SubElement(task, "owner")
    ET.SubElement(owner, "username").text = ""
    ET.SubElement(owner, "email").text = ""
    original_size = ET.SubElement(task, "original_size")
    ET.SubElement(original_size, "width").text = str(frame_size[0])
    ET.SubElement(original_size, "height").text = str(frame_size[1])
    ET.SubElement(meta, "dumped").text = timestamp

    for track_id, track in sorted(tracks.items()):
        if not track.states:
            continue
        if track.label not in LABELS or track.kind != LABELS[track.label]["kind"]:
            raise ValueError(f"Unsupported label/shape type for track {track_id}: {track.label}/{track.kind}")
        track_node = ET.SubElement(root, "track", {
            "id": str(track_id), "label": track.label, "source": "auto",
        })
        states = sorted(track.states, key=lambda state: state["frame"])
        mutable_attributes = {
            name for name, spec in LABELS[track.label]["attributes"].items()
            if spec["mutable"]
        }
        first_attributes = states[0]["attributes"]
        for name, spec in LABELS[track.label]["attributes"].items():
            if not spec["mutable"]:
                value = first_attributes.get(
                    name, (defaults or {}).get(track.label, {}).get(name, spec["default"]),
                )
                ET.SubElement(track_node, "attribute", {"name": name}).text = value
        last_state = states[-1]
        for state in states:
            _append_shape(
                track_node, track.kind, state,
                outside=state.get("outside", False),
                mutable_attributes=mutable_attributes,
            )
        if not last_state.get("outside") and last_state["frame"] < frame_count - 1:
            _append_shape(
                track_node, track.kind,
                {**last_state, "frame": frame_count - 1},
                outside=True,
                mutable_attributes=mutable_attributes,
            )
    ET.indent(root, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def _append_shape(
    track_node, kind: str, state: dict[str, Any], outside: bool,
    mutable_attributes: set[str],
) -> None:
    frame = str(state["frame"])
    points = state["points"]
    if kind == "box":
        shape = ET.SubElement(track_node, "box", {
            "frame": frame,
            "xtl": f"{points[0]:.2f}", "ytl": f"{points[1]:.2f}",
            "xbr": f"{points[2]:.2f}", "ybr": f"{points[3]:.2f}",
            "outside": "1" if outside else "0",
            "occluded": "1" if state.get("occluded") else "0",
            "keyframe": "1", "z_order": "0",
        })
    else:
        coordinates = [
            f"{points[index]:.2f},{points[index + 1]:.2f}"
            for index in range(0, len(points), 2)
        ]
        shape = ET.SubElement(track_node, kind, {
            "frame": frame, "points": ";".join(coordinates),
            "outside": "1" if outside else "0",
            "occluded": "1" if state.get("occluded") else "0",
            "keyframe": "1", "z_order": "0",
        })
    for name, value in sorted(state["attributes"].items()):
        if name in mutable_attributes:
            ET.SubElement(shape, "attribute", {"name": name}).text = value


def choose_device(requested: str, torch) -> str:
    if requested == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if requested.startswith("cuda") and not torch.cuda.is_available():
        raise ValueError(f"CUDA was requested but is unavailable: {requested}")
    return requested


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path, help="Directory of ordered image frames for one clip")
    parser.add_argument("--output", type=Path, required=True, help="CVAT video 1.1 XML output path")
    parser.add_argument("--run-report", type=Path, help="Write model, threshold, and runtime details as JSON")
    parser.add_argument("--labels-config", type=Path, help="Optional labels_v0.json defaults")
    parser.add_argument("--mask2former-model", default=MASK2FORMER_MODEL)
    parser.add_argument("--sam2-model", default=SAM2_MODEL)
    parser.add_argument("--no-sam2", action="store_true", help="Export sampled keyframes for CVAT interpolation only")
    parser.add_argument("--keyframe-stride", type=int, default=5)
    parser.add_argument("--min-area", type=int, default=24)
    parser.add_argument("--track-iou", type=float, default=0.1)
    parser.add_argument("--sam2-batch", type=int, default=None,
                        help="Propagate at most N objects per SAM 2.1 session to limit VRAM (default: all at once)")
    parser.add_argument("--device", default="auto", help="auto, cpu, or cuda")
    args = parser.parse_args()
    if args.keyframe_stride < 1 or args.min_area < 1 or not 0 <= args.track_iou <= 1:
        parser.error("keyframe-stride/min-area must be positive and track-iou must be in [0, 1]")
    try:
        import cv2
        import numpy as np
        import torch
    except ImportError as exc:
        parser.error(
            "Model execution requires torch, transformers, numpy, Pillow, and OpenCV. "
            "See requirements-prelabel.txt and the README for GPU setup."
        )
    try:
        device = choose_device(args.device, torch)
        labels_config = args.labels_config
        bundled_config = Path(__file__).resolve().parents[1] / "configs" / "labels_v0.json"
        if labels_config is None and bundled_config.is_file():
            labels_config = bundled_config
        defaults = load_attribute_defaults(labels_config)
        start = time.monotonic()
        frames, paths = load_frames(args.frames)
        if len(frames) != 50 or frames[0].width != 1280:
            raise ValueError(
                f"Guideline v0 expects 50 frames at 1280 px wide; "
                f"received {len(frames)} frames at {frames[0].width}px"
            )
        detections, detection_report, mask_model, mask_processor = detect_keyframes(
            frames, args.keyframe_stride, args.mask2former_model,
            device, args.min_area, defaults, cv2, np,
        )
        tracks = associate_tracks(
            detections, args.track_iou, detection_report["keyframes"],
        )
        del mask_model, mask_processor
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        propagated, sam_seconds = None, 0.0
        use_sam2 = not args.no_sam2 and bool(tracks)
        if use_sam2:
            propagated, sam_seconds = propagate_sam2(
                frames, tracks, args.sam2_model, device, np,
                batch_size=args.sam2_batch,
            )
        tracks = build_tracks(
            tracks, len(frames), frames, defaults, cv2, np,
            propagated=propagated, min_area=args.min_area,
        )
        write_cvat_xml(
            args.output, paths[0].parent.name, len(frames), tracks, frames[0].size,
            defaults,
        )
        import transformers
        report = {
            "input_frames": len(paths),
            "frame_size": list(frames[0].size),
            "mask2former_model": args.mask2former_model,
            "sam2_model": args.sam2_model if use_sam2 else None,
            "device": device,
            "torch_version": torch.__version__,
            "transformers_version": transformers.__version__,
            "keyframe_stride": args.keyframe_stride,
            "minimum_drivable_component_area_px": args.min_area,
            "minimum_box_height_px": MIN_BOX_HEIGHT_PX,
            "minimum_lane_length_px": MIN_LANE_LENGTH_PX,
            "occlusion_tolerance_frames": OCCLUSION_TOLERANCE_FRAMES,
            "sampling_fps": 5,
            "track_iou_threshold": args.track_iou,
            "mask2former_score_threshold": "argmax (not applicable to semantic output)",
            "sam2_used": use_sam2,
            "sam2_batch_size": args.sam2_batch if use_sam2 else None,
            "keyframes": detection_report["keyframes"],
            "mapillary_class_ids": detection_report["class_ids"],
            "tracks_exported": len(tracks),
            "mask2former_seconds": detection_report["model_seconds"],
            "sam2_seconds": sam_seconds,
            "total_seconds": round(time.monotonic() - start, 2),
            "output": str(args.output),
            "attribute_defaults": defaults,
            "automated_review_limits": [
                "drivable direct/alternative roles require visual confirmation",
                "traffic_light type/facing and traffic_sign group/facing require visual confirmation",
                "lane style/color/kind require visual confirmation; dashed markings may split into components",
                "mask absence cannot distinguish occlusion from leaving the image",
                "scene cuts and clipped/occluded regions require manual review",
            ],
        }
        if args.run_report:
            args.run_report.parent.mkdir(parents=True, exist_ok=True)
            args.run_report.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        print("Review every pre-label track and attribute in CVAT before use.")
    except (OSError, ValueError, RuntimeError, ET.ParseError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
