"""Shared CVAT video 1.1 parsing and geometry/metric helpers."""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class State:
    frame: int
    label: str
    track_id: str
    kind: str
    points: tuple[float, ...]
    attributes: dict[str, str]
    occluded: bool = False


@dataclass
class Track:
    track_id: str
    label: str
    kind: str
    keyframes: dict[int, State | None]

    def at(self, frame: int) -> State | None:
        keys = sorted(self.keyframes)
        prior = [key for key in keys if key <= frame]
        if not prior:
            return None
        start = prior[-1]
        state = self.keyframes[start]
        if state is None:
            return None
        following = [key for key in keys if key > frame]
        if not following:
            return state
        end = following[0]
        next_state = self.keyframes[end]
        if next_state is None or next_state.kind != state.kind or len(next_state.points) != len(state.points):
            return state
        ratio = (frame - start) / (end - start)
        points = tuple(a + (b - a) * ratio for a, b in zip(state.points, next_state.points))
        return State(
            frame, state.label, state.track_id, state.kind, points,
            state.attributes, state.occluded,
        )


@dataclass
class Annotation:
    tracks: list[Track]
    frame_count: int | None
    unsupported: list[str]

    def objects_at(self, frame: int) -> list[State]:
        return [state for track in self.tracks if (state := track.at(frame)) is not None]


def _points(node: ET.Element, kind: str) -> tuple[float, ...]:
    if kind == "box":
        return tuple(float(node.attrib[name]) for name in ("xtl", "ytl", "xbr", "ybr"))
    raw = node.attrib.get("points", "")
    try:
        return tuple(float(value) for pair in raw.split(";") for value in pair.split(","))
    except ValueError as exc:
        raise ValueError(f"Invalid points in CVAT {kind}: {raw!r}") from exc


def _attributes(node: ET.Element) -> dict[str, str]:
    return {item.attrib["name"]: item.text or "" for item in node.findall("attribute")}


def load_annotation(path: str | Path) -> Annotation:
    source = Path(path)
    try:
        root = ET.parse(source).getroot()
    except (ET.ParseError, OSError) as exc:
        raise ValueError(f"Cannot read CVAT XML {source}: {exc}") from exc
    if root.tag != "annotations":
        raise ValueError(f"{source} is not a CVAT video 1.1 annotations XML")

    size = root.findtext("./meta/task/size")
    frame_count = int(size) if size and size.isdigit() else None
    tracks: list[Track] = []
    unsupported: list[str] = []
    for element in root.findall("track"):
        track_id = element.attrib.get("id", "")
        label = element.attrib.get("label", "")
        track_attributes = _attributes(element)
        keyframes: dict[int, State | None] = {}
        kinds: set[str] = set()
        for shape in list(element):
            if shape.tag == "attribute":
                continue
            if shape.tag not in {"box", "polygon", "polyline"}:
                unsupported.append(f"track {track_id}: {shape.tag}")
                continue
            frame = int(shape.attrib["frame"])
            if frame in keyframes:
                raise ValueError(f"Duplicate frame {frame} in track {track_id}")
            kind = shape.tag
            kinds.add(kind)
            if shape.attrib.get("outside", "0") == "1":
                keyframes[frame] = None
                continue
            points = _points(shape, kind)
            if kind == "box" and (len(points) != 4 or points[2] < points[0] or points[3] < points[1]):
                raise ValueError(f"Invalid box geometry in track {track_id}, frame {frame}")
            attributes = {**track_attributes, **_attributes(shape)}
            keyframes[frame] = State(
                frame, label, track_id, kind, points, attributes,
                shape.attrib.get("occluded", "0") == "1",
            )
        if len(kinds) > 1:
            raise ValueError(f"Track {track_id} changes shape type: {sorted(kinds)}")
        tracks.append(Track(track_id, label, next(iter(kinds), ""), keyframes))
    return Annotation(tracks, frame_count, unsupported)


def infer_frame_count(*annotations: Annotation, override: int | None = None) -> int:
    if override is not None:
        if override < 1:
            raise ValueError("--frames must be a positive integer")
        return override
    counts = [item.frame_count for item in annotations if item.frame_count]
    if counts:
        return max(counts)
    last_frame = max(
        (frame for ann in annotations for track in ann.tracks for frame in track.keyframes),
        default=-1,
    )
    if last_frame < 0:
        raise ValueError("Could not infer video length; provide --frames")
    return last_frame + 1


def polygon_area(points: tuple[float, ...]) -> float:
    pairs = list(zip(points[::2], points[1::2]))
    if len(pairs) < 3:
        return 0.0
    return abs(sum(
        x1 * y2 - x2 * y1
        for (x1, y1), (x2, y2) in zip(pairs, pairs[1:] + pairs[:1])
    )) / 2


def _edges(points: tuple[float, ...]) -> list[tuple[float, float, float, float]]:
    vertices = list(zip(points[::2], points[1::2]))
    return list(zip(
        [v[0] for v in vertices],
        [v[1] for v in vertices],
        [v[0] for v in vertices[1:] + vertices[:1]],
        [v[1] for v in vertices[1:] + vertices[:1]],
    ))


def _scan_intervals(points: tuple[float, ...], y: float) -> list[tuple[float, float]]:
    crossings: list[float] = []
    for x1, y1, x2, y2 in _edges(points):
        if (y1 <= y < y2) or (y2 <= y < y1):
            crossings.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    crossings.sort()
    return [(crossings[i], crossings[i + 1]) for i in range(0, len(crossings) - 1, 2)]


def _overlap_width(a: tuple[float, ...], b: tuple[float, ...], y: float) -> float:
    ia, ib = _scan_intervals(a, y), _scan_intervals(b, y)
    return sum(max(0.0, min(x2, z2) - max(x1, z1)) for x1, x2 in ia for z1, z2 in ib)


def _crossing_y(
    first: tuple[float, float, float, float],
    second: tuple[float, float, float, float],
) -> float | None:
    x1, y1, x2, y2 = first
    x3, y3, x4, y4 = second
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-12:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / den
    if 0 < t < 1 and 0 < u < 1:
        return y1 + t * (y2 - y1)
    return None


def polygon_iou(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    area_a, area_b = polygon_area(a), polygon_area(b)
    if area_a + area_b <= 0:
        return 0.0
    ea, eb = _edges(a), _edges(b)
    breaks = {y for _, y in zip(a[::2], a[1::2])}
    breaks.update(b[1::2])
    for edge_a in ea:
        for edge_b in eb:
            value = _crossing_y(edge_a, edge_b)
            if value is not None:
                breaks.add(value)
    ordered = sorted(breaks)
    intersection = 0.0
    for low, high in zip(ordered, ordered[1:]):
        if high - low <= 1e-12:
            continue
        epsilon = min((high - low) * 1e-7, 1e-8)
        y0, y1 = low + epsilon, high - epsilon
        intersection += (_overlap_width(a, b, y0) + _overlap_width(a, b, y1)) * (high - low) / 2
    union = area_a + area_b - intersection
    if union <= 0:
        return 0.0
    return max(0.0, min(1.0, intersection / union))


def box_iou(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    inter = max(0.0, min(ax2, bx2) - max(ax1, bx1)) * max(0.0, min(ay2, by2) - max(ay1, by1))
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / union if union > 0 else 0.0


def polyline_deviation(a: tuple[float, ...], b: tuple[float, ...], samples: int = 50) -> float | None:
    va, vb = list(zip(a[::2], a[1::2])), list(zip(b[::2], b[1::2]))
    if len(va) < 2 or len(vb) < 2:
        return None

    def x_at(vertices: list[tuple[float, float]], y: float) -> float | None:
        result = []
        for (x1, y1), (x2, y2) in zip(vertices, vertices[1:]):
            if min(y1, y2) <= y <= max(y1, y2) and y1 != y2:
                result.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        return sum(result) / len(result) if result else None

    low = max(min(y for _, y in va), min(y for _, y in vb))
    high = min(max(y for _, y in va), max(y for _, y in vb))
    if high < low:
        return None
    diffs = []
    for i in range(samples):
        y = low if samples == 1 else low + (high - low) * i / (samples - 1)
        xa, xb = x_at(va, y), x_at(vb, y)
        if xa is not None and xb is not None:
            diffs.append(abs(xa - xb))
    return sum(diffs) / len(diffs) if diffs else None


def shape_score(a: State, b: State) -> float:
    if a.label != b.label or a.kind != b.kind:
        return -1.0
    if a.kind == "box":
        return box_iou(a.points, b.points)
    if a.kind == "polygon":
        return polygon_iou(a.points, b.points)
    deviation = polyline_deviation(a.points, b.points)
    return -1.0 if deviation is None else 1.0 / (1.0 + deviation)


def hungarian_max(scores: list[list[float]]) -> list[tuple[int, int]]:
    """Maximum-weight rectangular assignment; callers filter incompatible pairs."""
    rows = len(scores)
    cols = max((len(row) for row in scores), default=0)
    if not rows or not cols:
        return []
    n = max(rows, cols)
    maximum = max((value for row in scores for value in row), default=0.0)
    costs = [[maximum] * n for _ in range(n)]
    for i, row in enumerate(scores):
        for j, value in enumerate(row):
            costs[i][j] = maximum - value
    u, v, p, way = [0.0] * (n + 1), [0.0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv, used = [math.inf] * (n + 1), [False] * (n + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], math.inf, 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = costs[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    return [(p[j] - 1, j - 1) for j in range(1, n + 1) if p[j] and p[j] <= rows and j <= cols]


def match_objects(
    left: list[State],
    right: list[State],
    iou_threshold: float = 0.5,
    polyline_px: float = 5.0,
) -> list[tuple[State, State, float]]:
    scores = [[shape_score(a, b) for b in right] for a in left]
    accepted: list[tuple[State, State, float]] = []
    for i, j in hungarian_max(scores):
        score = scores[i][j]
        if score < 0:
            continue
        a, b = left[i], right[j]
        if a.kind == "polyline":
            deviation = polyline_deviation(a.points, b.points)
            if deviation is not None and deviation <= polyline_px:
                accepted.append((a, b, deviation))
        elif score >= iou_threshold:
            accepted.append((a, b, score))
    return accepted


def compare_annotations(
    left: Annotation,
    right: Annotation,
    frames: int,
    iou_threshold: float = 0.5,
    polyline_px: float = 5.0,
) -> dict:
    counts: dict[str, dict[str, int]] = {}
    attribute_pairs: dict[str, list[tuple[str, str]]] = {}
    line_deviations: list[float] = []
    matched_per_frame: dict[int, list[tuple[State, State]]] = {}
    for frame in range(frames):
        a_items, b_items = left.objects_at(frame), right.objects_at(frame)
        labels = {item.label for item in a_items + b_items}
        pairs = match_objects(a_items, b_items, iou_threshold, polyline_px)
        matched_per_frame[frame] = [(a, b) for a, b, _ in pairs]
        for label in labels:
            row = counts.setdefault(label, {"a": 0, "b": 0, "tp": 0})
            row["a"] += sum(item.label == label for item in a_items)
            row["b"] += sum(item.label == label for item in b_items)
            row["tp"] += sum(a.label == label for a, _, _ in pairs)
        for a, b, value in pairs:
            if a.kind == "polyline":
                line_deviations.append(value)
            for name in set(a.attributes) | set(b.attributes):
                attribute_pairs.setdefault(name, []).append(
                    (a.attributes.get(name, ""), b.attributes.get(name, ""))
                )
    total = {key: sum(row[key] for row in counts.values()) for key in ("a", "b", "tp")}
    precision = total["tp"] / total["b"] if total["b"] else 0.0
    recall = total["tp"] / total["a"] if total["a"] else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    kappas = {}
    for name, pairs in sorted(attribute_pairs.items()):
        if not pairs:
            continue
        observed = sum(a == b for a, b in pairs) / len(pairs)
        categories = set(value for pair in pairs for value in pair)
        expected = sum(
            (sum(a == category for a, _ in pairs) / len(pairs))
            * (sum(b == category for _, b in pairs) / len(pairs))
            for category in categories
        )
        kappas[name] = None if expected == 1 else (observed - expected) / (1 - expected)

    transitions = 0
    for track_set in (left.tracks, right.tracks):
        for track in track_set:
            previous: dict[str, str] | None = None
            for frame in range(frames):
                state = track.at(frame)
                if state is None:
                    previous = None
                    continue
                if previous is not None:
                    transitions += sum(
                        previous.get(key) != state.attributes.get(key)
                        for key in set(previous) | set(state.attributes)
                    )
                previous = state.attributes

    # A track from A mapping to different IDs in B (or vice versa) indicates
    # cross-annotator identity instability, not a fully validated object switch.
    mappings: dict[tuple[str, str], set[str]] = {}
    for pairs in matched_per_frame.values():
        for a, b in pairs:
            mappings.setdefault(("a", a.track_id), set()).add(b.track_id)
            mappings.setdefault(("b", b.track_id), set()).add(a.track_id)
    id_disagreements = sum(max(0, len(values) - 1) for values in mappings.values())
    return {
        "overall": {
            "a_objects": total["a"], "b_objects": total["b"], "matches": total["tp"],
            "precision": precision, "recall": recall, "f1": f1,
        },
        "per_class": {
            label: {
                **row,
                "precision": row["tp"] / row["b"] if row["b"] else 0.0,
                "recall": row["tp"] / row["a"] if row["a"] else 0.0,
                "f1": (
                    2 * row["tp"] / (row["a"] + row["b"])
                    if row["a"] + row["b"] else 0.0
                ),
            }
            for label, row in sorted(counts.items())
        },
        "kappa": kappas,
        "mean_polyline_deviation_px": (
            sum(line_deviations) / len(line_deviations) if line_deviations else None
        ),
        "attribute_transitions": transitions,
        "id_mapping_disagreements": id_disagreements,
        "matched_per_frame": matched_per_frame,
    }


def jsonable_metrics(metrics: dict) -> dict:
    return {key: value for key, value in metrics.items() if key != "matched_per_frame"}


def format_metrics(metrics: dict) -> str:
    overall = metrics["overall"]
    lines = [
        f"Objects: A={overall['a_objects']} B={overall['b_objects']} matched={overall['matches']}",
        f"Precision={overall['precision']:.3f} Recall={overall['recall']:.3f} F1={overall['f1']:.3f}",
        "Per-class:",
    ]
    for label, row in metrics["per_class"].items():
        lines.append(
            f"  {label}: A={row['a']} B={row['b']} TP={row['tp']} "
            f"P={row['precision']:.3f} R={row['recall']:.3f} F1={row['f1']:.3f}"
        )
    lines.append("Attribute Cohen's kappa:")
    lines.extend(f"  {key}: {'undefined' if value is None else f'{value:.3f}'}"
                 for key, value in metrics["kappa"].items())
    deviation = metrics["mean_polyline_deviation_px"]
    lines.append(
        "Mean polyline deviation: "
        + ("n/a" if deviation is None else f"{deviation:.2f} px")
    )
    lines.append(f"ID mapping disagreements (proxy): {metrics['id_mapping_disagreements']}")
    lines.append(f"Attribute transitions (unverified flicker proxy): {metrics['attribute_transitions']}")
    return "\n".join(lines)
