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
        "color": "#e74c3c",
        "attributes": {
            "position": (["L1", "R1", "L2", "R2", "other"], "other"),
            "style": (["solid", "dashed"], "solid"),
            "color": (["white", "yellow", "other"], "white"),
            "kind": (["single", "double"], "single"),
        },
    },
    "road_curb": {
        "kind": "polyline",
        "color": "#f39c12",
        "attributes": {},
    },
    "drivable": {
        "kind": "polygon",
        "color": "#2ecc71",
        "attributes": {"area_type": (["direct", "alternative"], "direct")},
    },
    "traffic_light": {
        "kind": "box",
        "color": "#3498db",
        "attributes": {
            "color": (["red", "yellow", "green", "off", "unknown"], "unknown"),
            "type": (["vehicle", "pedestrian", "beacon"], "vehicle"),
            "facing": (["front", "side", "back"], "front"),
        },
    },
}

MAPILLARY_CLASSES = {
    "lane": {"lane marking - general", "lane marking general"},
    "road_curb": {"curb"},
    "drivable": {"road", "service lane"},
    "traffic_light": {"traffic light"},
}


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
        label: {name: spec[1] for name, spec in details["attributes"].items()}
        for label, details in LABELS.items()
    }
    if config_path is None:
        return defaults
    if not config_path.is_file():
        raise ValueError(f"Label config does not exist: {config_path}")
    data = json.loads(config_path.read_text(encoding="utf-8"))
    raw_labels = data.get("labels", data)
    if isinstance(raw_labels, list):
        raw_labels = {
            item.get("name"): item for item in raw_labels if isinstance(item, dict)
        }
    if not isinstance(raw_labels, dict):
        raise ValueError("Label config must contain a 'labels' object or list")
    for label, details in raw_labels.items():
        if label not in defaults or not isinstance(details, dict):
            continue
        attributes = details.get("attributes", {})
        if not isinstance(attributes, dict):
            continue
        for name, spec in attributes.items():
            if name not in defaults[label]:
                continue
            if isinstance(spec, dict) and spec.get("default") is not None:
                value = str(spec["default"])
            elif isinstance(spec, str):
                value = spec
            else:
                continue
            allowed = LABELS[label]["attributes"][name][0]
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
    previous: list[Detection] = []
    next_id = 1
    by_frame: dict[int, list[Detection]] = {}
    for detection in detections:
        by_frame.setdefault(detection.frame, []).append(detection)
    frames = sorted(set(by_frame) | set(frame_indices or []))
    for frame in frames:
        current = by_frame.get(frame, [])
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
        for old_index, old in enumerate(previous):
            if old_index not in matched_previous:
                tracks[old.track_id].states.append({
                    "frame": frame,
                    "points": old.points,
                    "attributes": old.attributes,
                    "outside": True,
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
                "attributes": detection.attributes,
                "mask": detection.mask,
            })
        previous = current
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
    for index in range(1, len(values) - 1):
        if values[index] not in {"unknown", "off"} and values[index - 1] == values[index + 1] != values[index]:
            stable[index] = values[index - 1]
    return stable


def _geometry(mask, label: str, min_area: int, cv2, np):
    count, components, stats, _ = cv2.connectedComponentsWithStats(
        mask.astype("uint8"), connectivity=8,
    )
    results = []
    for component_id in range(1, count):
        area = int(stats[component_id, cv2.CC_STAT_AREA])
        if area < min_area:
            continue
        component = components == component_id
        x, y, width, height, _ = (int(value) for value in stats[component_id])
        kind = LABELS[label]["kind"]
        if kind == "box":
            points = (float(x), float(y), float(x + width), float(y + height))
        elif kind == "polygon":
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
            for row in np.unique(rows):
                xs = columns[rows == row]
                vertices.append((float(np.median(xs)), float(row)))
            if len(vertices) < 2:
                continue
            step = max(1, len(vertices) // 64)
            vertices = vertices[::step]
            if vertices[-1] != (float(np.median(columns[rows == rows.max()])), float(rows.max())):
                vertices.append((float(np.median(columns[rows == rows.max()])), float(rows.max())))
            points = tuple(value for xy in vertices for value in xy)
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
        del inputs, output, segmentation
    return detections, {
        "keyframes": keyframes,
        "model_seconds": round(time.monotonic() - started, 2),
        "class_ids": labels,
    }, model, processor


def propagate_sam2(frames, tracks, model_name: str, device: str, np):
    try:
        import torch
        from transformers import Sam2VideoModel, Sam2VideoProcessor
    except ImportError as exc:
        raise RuntimeError(
            "SAM 2.1 video inference needs a Transformers release providing "
            "Sam2VideoModel and Sam2VideoProcessor."
        ) from exc

    started = time.monotonic()
    dtype = torch.float16 if device.startswith("cuda") else torch.float32
    processor = Sam2VideoProcessor.from_pretrained(model_name)
    model = Sam2VideoModel.from_pretrained(model_name, torch_dtype=dtype).to(device).eval()
    session = processor.init_video_session(video=frames, inference_device=device)
    prompts: dict[int, list[dict[str, Any]]] = {}
    for track in tracks.values():
        for state in track.states:
            if state.get("outside"):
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
    candidates = [state for state in track.states if state["frame"] <= frame]
    attributes = dict(candidates[-1]["attributes"] if candidates else defaults[track.label])
    if track.label == "traffic_light":
        attributes["color"] = _classify_light_color(image, mask, cv2)
    return attributes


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
        return tracks
    result: dict[int, TrackResult] = {}
    visible_at: dict[int, bool] = {}
    for frame_index in range(frame_count):
        frame_masks = propagated.get(frame_index, {})
        visible_ids: set[int] = set()
        for track_id, mask in frame_masks.items():
            original = tracks.get(track_id)
            if original is None:
                continue
            geometry = _geometry(mask, original.label, min_area, cv2, np)
            if not geometry:
                continue
            component, points = max(geometry, key=lambda row: int(row[0].sum()))
            attrs = _attributes_for_frame(original, frame_index, frames[frame_index], component, defaults, cv2)
            track = result.setdefault(
                track_id, TrackResult(track_id, original.label, original.kind),
            )
            track.states.append({
                "frame": frame_index, "points": points, "attributes": attrs,
            })
            visible_at[track_id] = True
            visible_ids.add(track_id)
        for track_id, track in result.items():
            if visible_at.get(track_id) and track_id not in visible_ids:
                previous_state = track.states[-1]
                track.states.append({
                    "frame": frame_index,
                    "points": previous_state["points"],
                    "attributes": previous_state["attributes"],
                    "outside": True,
                })
                visible_at[track_id] = False
    for track in result.values():
        track.states.sort(key=lambda state: state["frame"])
        if track.label == "traffic_light":
            colors = _stabilize_colors([state["attributes"]["color"] for state in track.states])
            for state, color in zip(track.states, colors):
                state["attributes"]["color"] = color
    return result


def write_cvat_xml(
    path: Path,
    clip_name: str,
    frame_count: int,
    tracks: dict[int, TrackResult],
    frame_size: tuple[int, int],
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
        ET.SubElement(label_node, "type").text = details["kind"]
        attributes_node = ET.SubElement(label_node, "attributes")
        for name, (values, default) in details["attributes"].items():
            attribute = ET.SubElement(attributes_node, "attribute")
            ET.SubElement(attribute, "name").text = name
            ET.SubElement(attribute, "mutable").text = "true"
            ET.SubElement(attribute, "input_type").text = "select"
            ET.SubElement(attribute, "default_value").text = default
            ET.SubElement(attribute, "values").text = "\n".join(values)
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
        track_node = ET.SubElement(root, "track", {
            "id": str(track_id), "label": track.label, "source": "auto",
        })
        states = sorted(track.states, key=lambda state: state["frame"])
        last_state = states[-1]
        for state in states:
            _append_shape(track_node, track.kind, state, outside=state.get("outside", False))
        if not last_state.get("outside") and last_state["frame"] < frame_count - 1:
            _append_shape(
                track_node, track.kind,
                {**last_state, "frame": frame_count - 1},
                outside=True,
            )
    ET.indent(root, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def _append_shape(track_node, kind: str, state: dict[str, Any], outside: bool) -> None:
    frame = str(state["frame"])
    points = state["points"]
    if kind == "box":
        shape = ET.SubElement(track_node, "box", {
            "frame": frame,
            "xtl": f"{points[0]:.2f}", "ytl": f"{points[1]:.2f}",
            "xbr": f"{points[2]:.2f}", "ybr": f"{points[3]:.2f}",
            "outside": "1" if outside else "0",
            "occluded": "0", "keyframe": "1", "z_order": "0",
        })
    else:
        coordinates = [
            f"{points[index]:.2f},{points[index + 1]:.2f}"
            for index in range(0, len(points), 2)
        ]
        shape = ET.SubElement(track_node, kind, {
            "frame": frame, "points": ";".join(coordinates),
            "outside": "1" if outside else "0",
            "occluded": "0", "keyframe": "1", "z_order": "0",
        })
    for name, value in sorted(state["attributes"].items()):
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
        if labels_config is None and Path("configs/labels_v0.json").is_file():
            labels_config = Path("configs/labels_v0.json")
        defaults = load_attribute_defaults(labels_config)
        start = time.monotonic()
        frames, paths = load_frames(args.frames)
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
            )
        tracks = build_tracks(
            tracks, len(frames), frames, defaults, cv2, np,
            propagated=propagated, min_area=args.min_area,
        )
        write_cvat_xml(
            args.output, paths[0].parent.name, len(frames), tracks, frames[0].size,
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
            "min_component_area_px": args.min_area,
            "track_iou_threshold": args.track_iou,
            "mask2former_score_threshold": "argmax (not applicable to semantic output)",
            "sam2_used": use_sam2,
            "keyframes": detection_report["keyframes"],
            "mapillary_class_ids": detection_report["class_ids"],
            "tracks_exported": len(tracks),
            "mask2former_seconds": detection_report["model_seconds"],
            "sam2_seconds": sam_seconds,
            "total_seconds": round(time.monotonic() - start, 2),
            "output": str(args.output),
            "attribute_defaults": defaults,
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
