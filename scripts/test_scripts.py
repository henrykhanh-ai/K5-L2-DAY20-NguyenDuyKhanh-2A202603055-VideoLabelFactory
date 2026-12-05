import csv
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from cvat_video import (
    compare_annotations, hungarian_max, load_annotation, polygon_iou,
)
from prelabel_video import (
    Detection, LABELS, TrackResult, _stabilize_colors, assign_lane_positions,
    associate_tracks, build_tracks, class_ids, geometry_meets_guideline,
    load_attribute_defaults, write_cvat_xml,
)
from check_tracks import inspect_annotation
from create_cvat_tasks import (
    build_plan, create_tasks, discover_videos, load_assignment_plan,
    main as create_cvat_tasks_main,
)
from make_clips import SourceRecord, expected_frame_names, load_sources, validate_dataset


class PixelMask:
    def __init__(self, pixels):
        self.pixels = set(pixels)

    def __and__(self, other):
        return PixelMask(self.pixels & other.pixels)

    def __or__(self, other):
        return PixelMask(self.pixels | other.pixels)

    def sum(self):
        return len(self.pixels)


def cvat_xml(box_right: str = "10", attr: str = "red", outside: str = "") -> str:
    return f"""<?xml version="1.0"?>
<annotations>
  <meta><task><size>3</size></task></meta>
  <track id="1" label="traffic_light">
    <attribute name="type">vehicle</attribute>
    <attribute name="facing">front</attribute>
    <box frame="0" xtl="0" ytl="0" xbr="{box_right}" ybr="10" keyframe="1">
      <attribute name="color">{attr}</attribute>
    </box>
    <box frame="2" xtl="0" ytl="0" xbr="{box_right}" ybr="10" outside="{1 if outside else 0}" keyframe="1">
      <attribute name="color">{attr}</attribute>
    </box>
  </track>
</annotations>
"""


class CvatToolTests(unittest.TestCase):
    def test_parser_interpolates_box_and_attributes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "annotation.xml"
            path.write_text(cvat_xml(), encoding="utf-8")
            annotation = load_annotation(path)
            state = annotation.objects_at(1)[0]
            self.assertEqual(state.points, (0.0, 0.0, 10.0, 10.0))
            self.assertEqual(state.attributes["color"], "red")
            self.assertEqual(state.attributes["facing"], "front")

    def test_polygon_iou_for_identical_and_disjoint_shapes(self):
        square = (0, 0, 10, 0, 10, 10, 0, 10)
        shifted = (20, 20, 30, 20, 30, 30, 20, 30)
        self.assertAlmostEqual(polygon_iou(square, square), 1.0, places=5)
        self.assertAlmostEqual(polygon_iou(square, shifted), 0.0, places=5)

    def test_hungarian_returns_global_assignment(self):
        self.assertEqual(set(hungarian_max([[0.9, 0.8], [0.85, 0.1]])), {(0, 1), (1, 0)})

    def test_iaa_identical_annotations_have_perfect_f1(self):
        with tempfile.TemporaryDirectory() as directory:
            path_a = Path(directory) / "a.xml"
            path_b = Path(directory) / "b.xml"
            report = Path(directory) / "iaa_report.md"
            path_a.write_text(cvat_xml(), encoding="utf-8")
            path_b.write_text(cvat_xml(), encoding="utf-8")
            metrics = compare_annotations(load_annotation(path_a), load_annotation(path_b), 3)
            self.assertEqual(metrics["overall"]["f1"], 1.0)
            self.assertEqual(metrics["overall"]["matches"], 3)
            script = Path(__file__).with_name("iaa_video.py")
            result = subprocess.run(
                [sys.executable, str(script), str(path_a), str(path_b), "--report", str(report)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("F1=1.000", result.stdout)
            self.assertIn("# IAA comparison", report.read_text(encoding="utf-8"))

    def test_iaa_detects_changed_box_as_non_match(self):
        with tempfile.TemporaryDirectory() as directory:
            path_a = Path(directory) / "a.xml"
            path_b = Path(directory) / "b.xml"
            path_a.write_text(cvat_xml("10"), encoding="utf-8")
            path_b.write_text(cvat_xml("30"), encoding="utf-8")
            metrics = compare_annotations(load_annotation(path_a), load_annotation(path_b), 3)
            self.assertLess(metrics["overall"]["f1"], 1.0)

    def test_iaa_all_pairs_pattern_and_file_override(self):
        from iaa_all_pairs import parse_overrides, resolve_path
        directory = Path("d")
        self.assertEqual(
            resolve_path(directory, "team_{clip}_R2_{name}.xml", "clip05_N4", "Quan", {}),
            directory / "team_clip05_N4_R2_Quan.xml",
        )
        overrides = parse_overrides(["Loan=other/loan.xml"])
        self.assertEqual(
            resolve_path(directory, "team_{clip}_{name}.xml", "clip05_N4", "Loan", overrides),
            Path("other/loan.xml"),
        )
        with self.assertRaises(ValueError):
            parse_overrides(["Loan"])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, height in (("An", "10"), ("Khanh", "10"), ("Quan", "30")):
                (root / f"team_clip05_N4_R2_{name}.xml").write_text(cvat_xml(height), encoding="utf-8")
            (root / "loan.xml").write_text(cvat_xml("10"), encoding="utf-8")
            out = root / "out"
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("iaa_all_pairs.py")),
                 "--dir", str(root), "--out", str(out),
                 "--pattern", "team_{clip}_R2_{name}.xml",
                 "--file", f"Loan={root / 'loan.xml'}"],
                capture_output=True, text=True, check=True,
            )
            summary = (out / "summary.md").read_text(encoding="utf-8")
            for pair in ("An – Khanh", "An – Loan", "Khanh – Quan", "Loan – Quan"):
                self.assertIn(pair, summary)
            self.assertEqual(len(list(out.glob("*.json"))), 6)

    def test_iaa_all_pairs_rejects_unsafe_input_and_reports_missing_pairs(self):
        from iaa_all_pairs import resolve_path, validate_names
        with self.assertRaises(ValueError):
            validate_names(["An", "An"])
        with self.assertRaises(ValueError):
            validate_names(["..", "An"])
        with self.assertRaises(ValueError):
            validate_names(["a/b"])
        with self.assertRaises(ValueError):
            validate_names(["a_b", "c"])
        from iaa_all_pairs import parse_overrides, validate_metrics
        validate_metrics({"overall": {"f1": 0.5}, "per_class": {"lane": {"f1": 1}},
                          "mean_polyline_deviation_px": None})
        for bad in ({"overall": {"f1": "x"}, "per_class": {}},
                    {"overall": {"f1": float("nan")}, "per_class": {}},
                    {"overall": {"f1": 0.5}, "per_class": {"lane": {}}},
                    {"overall": {"f1": 0.5}, "per_class": {}, "id_mapping_disagreements": "n"},
                    {"overall": {"f1": 0.5}, "per_class": {}, "mean_polyline_deviation_px": "n"}):
            with self.assertRaises((ValueError, KeyError)):
                validate_metrics(bad)
        with self.assertRaises(ValueError):
            parse_overrides(["Loan=a.xml", "Loan=b.xml"])
        with self.assertRaises(ValueError):
            resolve_path(Path("d"), "{missing}.xml", "c", "An", {})
        with self.assertRaises(ValueError):
            resolve_path(Path("d"), "../{name}.xml", "c", "An", {})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "team_clip05_N4_An.xml").write_text(cvat_xml(), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("iaa_all_pairs.py")),
                 "--dir", str(root), "--out", str(root / "out"), "--names", "An", "Quan"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Skipped (missing file): An-Quan", result.stderr)

    def test_prelabel_cli_counts_same_id_attribute_edit(self):
        with tempfile.TemporaryDirectory() as directory:
            prelabel = Path(directory) / "prelabel.xml"
            corrected = Path(directory) / "corrected.xml"
            prelabel.write_text(cvat_xml(attr="red"), encoding="utf-8")
            corrected.write_text(cvat_xml(attr="green"), encoding="utf-8")
            script = Path(__file__).with_name("prelabel_acceptance.py")
            result = subprocess.run(
                [sys.executable, str(script), str(prelabel), str(corrected)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("accept=0 edit=1 delete=0 missed=0", result.stdout)

    def test_prelabel_cli_counts_same_id_class_change_as_edit(self):
        with tempfile.TemporaryDirectory() as directory:
            prelabel = Path(directory) / "prelabel.xml"
            corrected = Path(directory) / "corrected.xml"
            prelabel.write_text(cvat_xml(), encoding="utf-8")
            corrected.write_text(
                cvat_xml().replace('label="traffic_light"', 'label="traffic_sign"'),
                encoding="utf-8",
            )
            script = Path(__file__).with_name("prelabel_acceptance.py")
            result = subprocess.run(
                [sys.executable, str(script), str(prelabel), str(corrected)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("accept=0 edit=1 delete=0 missed=0", result.stdout)

    def test_cvat_parser_ignores_outside_shapes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "annotation.xml"
            path.write_text(cvat_xml(outside="yes"), encoding="utf-8")
            annotation = load_annotation(path)
            self.assertEqual(len(annotation.objects_at(0)), 1)
            self.assertEqual(annotation.objects_at(2), [])

    def test_check_tracks_cli_reads_cvat_export(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "annotation.xml"
            path.write_text(cvat_xml(), encoding="utf-8")
            script = Path(__file__).with_name("check_tracks.py")
            result = subprocess.run(
                [sys.executable, str(script), str(path), "--frames", "3"],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("Tracks checked: 1", result.stdout)

    def test_gold_compare_reworks_when_major_errors_exceed_five_percent(self):
        with tempfile.TemporaryDirectory() as directory:
            annotator = Path(directory) / "annotator.xml"
            gold = Path(directory) / "gold.xml"
            qc = Path(directory) / "qc.csv"
            annotator.write_text(cvat_xml(), encoding="utf-8")
            gold.write_text(cvat_xml(), encoding="utf-8")
            with qc.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["severity"])
                writer.writeheader()
                writer.writerows({"severity": "major" if i < 4 else "none"} for i in range(60))
            script = Path(__file__).with_name("gold_compare.py")
            result = subprocess.run(
                [
                    sys.executable, str(script), str(annotator), str(gold),
                    "--qc", str(qc), "--sample-count", "60",
                ],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("Decision: Rework", result.stdout)

    def test_prelabel_export_is_readable_cvat_video_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prelabel.xml"
            track = TrackResult(1, "traffic_light", "box", [{
                "frame": 0,
                "points": (1.0, 2.0, 10.0, 12.0),
                "attributes": {"color": "red", "facing": "front", "type": "vehicle"},
            }])
            write_cvat_xml(path, "clip_01", 3, {1: track}, (640, 360))
            annotation = load_annotation(path)
            self.assertEqual(annotation.frame_count, 3)
            self.assertEqual(annotation.objects_at(1)[0].attributes["color"], "red")
            self.assertEqual(annotation.objects_at(1)[0].attributes["facing"], "front")
            self.assertEqual(annotation.unsupported, [])
            self.assertIsNone(annotation.tracks[0].at(2))
            root = ET.parse(path).getroot()
            self.assertEqual(root.findtext("./meta/task/original_size/width"), "640")
            self.assertEqual(root.findtext("./meta/task/segments/segment/stop"), "2")
            self.assertEqual(root.findtext("./meta/task/labels/label[name='traffic_light']/type"), "rectangle")
            self.assertEqual(root.findtext("./track/attribute[@name='facing']"), "front")
            self.assertIsNone(root.find("./track/box/attribute[@name='facing']"))

    def test_prelabel_keeps_id_for_ten_hidden_frames(self):
        detection = Detection(
            0, "lane", "polyline", PixelMask({1, 2}),
            (0.0, 0.0, 1.0, 1.0), {},
        )
        reappeared = Detection(
            11, "lane", "polyline", PixelMask({1, 2}),
            (0.0, 0.0, 1.0, 1.0), {},
        )
        tracks = associate_tracks([detection, reappeared], 0.1, list(range(12)))
        self.assertEqual(sorted(tracks), [1])
        self.assertEqual(sum(bool(state.get("occluded")) for state in tracks[1].states), 10)
        self.assertEqual(tracks[1].states[-1]["frame"], 11)

    def test_prelabel_opens_new_id_after_more_than_ten_hidden_frames(self):
        detection = Detection(
            0, "lane", "polyline", PixelMask({1, 2}),
            (0.0, 0.0, 1.0, 1.0), {},
        )
        reappeared = Detection(
            12, "lane", "polyline", PixelMask({1, 2}),
            (0.0, 0.0, 1.0, 1.0), {},
        )
        tracks = associate_tracks([detection, reappeared], 0.1, list(range(13)))
        self.assertEqual(sorted(tracks), [1, 2])
        outside = next(state for state in tracks[1].states if state.get("outside"))
        self.assertEqual(outside["frame"], 11)

    def test_sam_track_builder_applies_ten_frame_occlusion_rule(self):
        source = TrackResult(1, "lane", "polyline", [{
            "frame": 0, "points": (500.0, 300.0, 480.0, 100.0),
            "attributes": {"position": "L1", "style": "solid", "color": "white", "kind": "single"},
            "mask": PixelMask({1}),
        }])
        masks = {0: {1: PixelMask({1})}, 11: {1: PixelMask({1})}}
        frames = [type("Frame", (), {"width": 1280})() for _ in range(12)]
        with patch("prelabel_video._geometry", side_effect=lambda mask, *_: [(mask, source.states[0]["points"])]), \
             patch("prelabel_video._attributes_for_frame", return_value=dict(source.states[0]["attributes"])):
            result = build_tracks(
                {1: source}, 12, frames, {"lane": source.states[0]["attributes"]},
                None, None, propagated=masks, min_area=1,
            )
        self.assertEqual(sorted(result), [1])
        self.assertEqual(
            sum(bool(state.get("occluded")) for state in result[1].states), 10,
        )
        self.assertFalse(any(state.get("outside") for state in result[1].states))

    def test_track_qc_flags_duplicate_direct_drivable_tracks(self):
        xml = """<annotations><meta><task><size>2</size></task></meta>
<track id="1" label="drivable"><attribute name="area_type">direct</attribute>
<polygon frame="0" points="10,10;30,10;30,30;10,30" />
<polygon frame="1" points="10,10;30,10;30,30;10,30" /></track>
<track id="2" label="drivable"><attribute name="area_type">direct</attribute>
<polygon frame="0" points="40,10;60,10;60,30;40,30" />
<polygon frame="1" points="40,10;60,10;60,30;40,30" /></track></annotations>"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "annotation.xml"
            path.write_text(xml, encoding="utf-8")
            findings = inspect_annotation(load_annotation(path), 2)
        self.assertTrue(any("expected at most one" in message for _, _, message in findings))

    def test_track_qc_downgrades_all_occluded_track_to_review(self):
        boxes = "".join(
            f'<box frame="{frame}" xtl="0" ytl="0" xbr="10" ybr="20" occluded="1" keyframe="1">'
            '<attribute name="color">red</attribute></box>'
            for frame in range(3)
        )
        xml = (
            '<annotations><meta><task><size>3</size></task></meta>'
            '<track id="1" label="traffic_light"><attribute name="type">vehicle</attribute>'
            f'<attribute name="facing">front</attribute>{boxes}</track></annotations>'
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "annotation.xml"
            path.write_text(xml, encoding="utf-8")
            findings = inspect_annotation(load_annotation(path), 3)
        self.assertTrue(any(
            code == "QCV-21" and severity == "review" and "every keyframe is occluded" in message
            for code, severity, message in findings
        ))
        self.assertFalse(any(severity == "major" for _, severity, _ in findings))

    def test_track_qc_long_occlusion_is_review_not_major(self):
        def box(frame, occluded):
            return (
                f'<box frame="{frame}" xtl="0" ytl="0" xbr="10" ybr="20" '
                f'occluded="{occluded}" keyframe="1"><attribute name="color">red</attribute></box>'
            )
        boxes = box(0, 0) + "".join(box(frame, 1) for frame in range(1, 12)) + box(12, 0)
        xml = (
            '<annotations><meta><task><size>13</size></task></meta>'
            '<track id="1" label="traffic_light"><attribute name="type">vehicle</attribute>'
            f'<attribute name="facing">front</attribute>{boxes}</track></annotations>'
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "annotation.xml"
            path.write_text(xml, encoding="utf-8")
            findings = inspect_annotation(load_annotation(path), 13)
        self.assertTrue(any(
            code == "QCV-24" and severity == "review" and "more than 10" in message
            for code, severity, message in findings
        ))
        self.assertFalse(any(code == "QCV-24" and severity == "major" for code, severity, _ in findings))

    def test_guideline_schema_defaults_load_from_labels_v0_json(self):
        config = Path(__file__).resolve().parents[1] / "configs" / "labels_v0.json"
        defaults = load_attribute_defaults(config)
        self.assertEqual(set(defaults), {"lane", "drivable", "traffic_light", "traffic_sign"})
        self.assertEqual(defaults["lane"]["position"], "L1")
        self.assertEqual(defaults["traffic_sign"]["group"], "other")
        self.assertEqual(LABELS["traffic_sign"]["label_type"], "rectangle")

    def test_guideline_geometry_thresholds(self):
        self.assertFalse(geometry_meets_guideline("traffic_light", 10, 7, (0, 0, 10, 7)))
        self.assertTrue(geometry_meets_guideline("traffic_sign", 2, 8, (0, 0, 2, 8)))
        self.assertFalse(geometry_meets_guideline("lane", 1, 19, (0, 0, 0, 19)))
        self.assertTrue(geometry_meets_guideline("lane", 1, 20, (0, 0, 0, 20)))

    def test_lane_position_uses_bottommost_point_and_image_center(self):
        detections = [
            Detection(0, "lane", "polyline", None, (500, 300, 480, 100), {}),
            Detection(0, "lane", "polyline", None, (300, 300, 320, 100), {}),
            Detection(0, "lane", "polyline", None, (800, 300, 820, 100), {}),
            Detection(0, "lane", "polyline", None, (1000, 300, 980, 100), {}),
            Detection(0, "lane", "polyline", None, (100, 300, 120, 100), {}),
        ]
        assign_lane_positions(detections, 1280)
        self.assertEqual(
            [item.attributes["position"] for item in detections],
            ["L1", "L2", "R1", "R2", "other"],
        )

    def test_light_color_stabilizer_handles_short_noise_and_yellow_flashing(self):
        self.assertEqual(
            _stabilize_colors(["red", "yellow", "yellow", "red"]),
            ["red", "red", "red", "red"],
        )
        self.assertEqual(
            _stabilize_colors(["yellow", "off", "yellow", "off", "yellow"]),
            ["yellow"] * 5,
        )

    def test_no_sam_track_builder_stabilizes_light_colors(self):
        track = TrackResult(1, "traffic_light", "box", [
            {"frame": frame, "points": (0.0, 0.0, 8.0, 8.0),
             "attributes": {"color": color, "type": "vehicle", "facing": "front"}}
            for frame, color in enumerate(("red", "yellow", "yellow", "red"))
        ])
        result = build_tracks({1: track}, 4, [], {}, None, None)
        self.assertEqual(
            [state["attributes"]["color"] for state in result[1].states],
            ["red"] * 4,
        )

    def test_mask2former_label_ids_match_issue_classes(self):
        result = class_ids({
            2: "Curb", 13: "Road", 14: "Service Lane",
            24: "Lane Marking - General", 48: "Traffic Light",
            50: "Traffic Sign (front)", 51: "Traffic Sign (back)",
        })
        self.assertEqual(result["lane"], [24])
        self.assertEqual(result["drivable"], [13, 14])
        self.assertEqual(result["traffic_light"], [48])
        self.assertEqual(result["traffic_sign"], [50, 51])
        self.assertNotIn("road_curb", result)

    def test_sources_csv_requires_nonempty_source_and_license_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "clip.mp4").write_bytes(b"source")
            source_csv = root / "sources.csv"
            source_csv.write_text(
                "video_path,source_url,license\nclip.mp4,https://example.test,CC BY 4.0\n",
                encoding="utf-8",
            )
            sources = load_sources(source_csv, 1, 0.0, require_files=True)
            self.assertEqual(sources[0].path, (root / "clip.mp4").resolve())
            source_csv.write_text(
                "video_path,source_url,license\nclip.mp4,,\n", encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "must be non-empty"):
                load_sources(source_csv, 1, 0.0, require_files=True)

    def test_dataset_check_validates_ordered_frame_names_and_flags_duplicate_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            video = root / "clip_01.mp4"
            video.touch()
            frames_dir = root / "frames" / "clip_01"
            frames_dir.mkdir(parents=True)
            frames_dir.joinpath("frame_0000.jpg").write_bytes(b"same-frame")
            frames_dir.joinpath("frame_0001.jpg").write_bytes(b"same-frame")
            contact_sheet = root / "contact_sheets" / "clip_01.jpg"
            contact_sheet.parent.mkdir()
            contact_sheet.touch()
            source = SourceRecord(1, root / "source.mp4", "test source", "CC BY 4.0", 0.0)
            with patch(
                "make_clips.probe",
                return_value={"frames": 2, "width": 1280, "height": 720},
            ), patch("make_clips.probe_image_sequence", return_value=[(1280, 720)] * 2):
                errors, warnings, summaries = validate_dataset([source], root, 2, 1280, 5.0)
            self.assertEqual(errors, [])
            self.assertEqual(len(warnings), 1)
            self.assertEqual(summaries[0]["frames"], 2)
            self.assertEqual(
                expected_frame_names(2), ["frame_0000.jpg", "frame_0001.jpg"],
            )
            with patch(
                "make_clips.probe",
                return_value={"frames": 2, "width": 1280, "height": 720},
            ), patch("make_clips.probe_image_sequence", return_value=[(1280, 720), (640, 360)]):
                errors, _, _ = validate_dataset([source], root, 2, 1280, 5.0)
            self.assertTrue(any("expected width 1280, found 640x360" in error for error in errors))

    def test_cvat_task_script_discovers_videos_in_natural_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "clip_10.mp4").touch()
            (root / "clip_02.MP4").touch()
            (root / "contact_sheet.jpg").touch()
            (root / "frames").mkdir()
            videos = discover_videos(root)
        self.assertEqual([path.name for path in videos], ["clip_02.MP4", "clip_10.mp4"])
        self.assertEqual(
            build_plan(videos, "Lab 20"),
            [
                {"name": "Lab 20 clip_02", "input_file": str(videos[0])},
                {"name": "Lab 20 clip_10", "input_file": str(videos[1])},
            ],
        )

    def test_cvat_task_script_preview_writes_plan_without_sdk(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "clip_01.mp4").touch()
            report = root / "report.json"
            result = create_cvat_tasks_main([
                str(root), "--host", "https://cvat.example.com",
                "--project-id", "12", "--report", str(report),
            ])
            data = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(result, 0)
        self.assertEqual(data["status"], "preview")
        self.assertEqual(data["tasks"][0]["name"], "clip_01")
        self.assertNotIn("task_id", data["tasks"][0])

    def test_cvat_assignment_plan_creates_independent_overlap_tasks(self):
        config = Path(__file__).parents[1] / "configs" / "cvat_task_assignments_v0.json"
        round_name, assignments = load_assignment_plan(config)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            videos = []
            for clip in (
                "clip01_C01", "clip02_C07", "clip03_C03", "clip04_N2",
                "clip05_N4", "clip06_N6", "clip07_N5",
            ):
                video = root / f"{clip}.mp4"
                video.touch()
                videos.append(video)
            plan = build_plan(videos, "", assignments, round_name=round_name)

        self.assertEqual(len(plan), 10)
        overlap = [item for item in plan if item["clip"] == "clip05_N4"]
        self.assertEqual(
            {item["member"] for item in overlap},
            {"An", "Loan", "Quân", "Khánh"},
        )
        self.assertTrue(all(item["independent"] for item in overlap))
        self.assertEqual(
            next(item for item in plan if item["clip"] == "clip03_C03")["role"],
            "Annotator + Reviewer / QA",
        )
        self.assertEqual(
            next(
                item for item in overlap if item["member"] == "Quân"
            )["role"],
            "Annotator",
        )

    def test_cvat_task_script_uploads_one_video_per_project_task(self):
        class FakeTaskRequest:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

        class FakeResourceType:
            LOCAL = "local"

        class FakeTasks:
            def __init__(self):
                self.calls = []

            def create_from_data(self, **kwargs):
                self.calls.append(kwargs)
                return type("Task", (), {
                    "id": len(self.calls), "size": 50,
                })()

        fake_tasks = FakeTasks()
        client = type("Client", (), {"tasks": fake_tasks})()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            videos = []
            for name in ("clip_01.mp4", "clip_02.mp4"):
                video = root / name
                video.touch()
                videos.append(video)
            report = root / "tasks.json"
            created = create_tasks(
                client, FakeTaskRequest, FakeResourceType, "https://cvat.example.com/",
                7, build_plan(videos, ""), 1, report,
            )
            data = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(len(created), 2)
        self.assertEqual(data["status"], "completed")
        self.assertEqual(data["tasks"][1]["url"], "https://cvat.example.com/tasks/2")
        self.assertEqual(fake_tasks.calls[0]["spec"].kwargs, {
            "name": "clip_01", "project_id": 7,
        })
        self.assertEqual(fake_tasks.calls[0]["resources"], [str(videos[0])])
        self.assertEqual(fake_tasks.calls[0]["data_params"], {"frame_step": 1})

    def test_cvat_task_script_sets_assignee_id(self):
        class FakeTaskRequest:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

        class FakeResourceType:
            LOCAL = "local"

        class FakeTasks:
            def __init__(self):
                self.calls = []

            def create_from_data(self, **kwargs):
                self.calls.append(kwargs)
                return type("Task", (), {"id": 12, "size": 50})()

        fake_tasks = FakeTasks()
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "clip05_N4.mp4"
            video.touch()
            plan = [{
                "name": "Round 1 - An - clip05_N4 (independent)",
                "input_file": str(video),
                "assignee_id": 42,
                "member": "An",
                "role": "Annotator",
            }]
            created = create_tasks(
                type("Client", (), {"tasks": fake_tasks})(),
                FakeTaskRequest,
                FakeResourceType,
                "http://localhost:8080",
                7,
                plan,
                1,
                None,
            )

        self.assertEqual(len(created), 1)
        self.assertEqual(created[0]["task_id"], 12)
        self.assertEqual(fake_tasks.calls[0]["spec"].kwargs, {
            "name": "Round 1 - An - clip05_N4 (independent)",
            "project_id": 7,
            "assignee_id": 42,
        })

if __name__ == "__main__":
    unittest.main()
