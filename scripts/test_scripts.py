import csv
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
    Detection, TrackResult, associate_tracks, class_ids, write_cvat_xml,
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
            self.assertIsNone(annotation.tracks[0].at(2))
            root = ET.parse(path).getroot()
            self.assertEqual(root.findtext("./meta/task/original_size/width"), "640")
            self.assertEqual(root.findtext("./meta/task/segments/segment/stop"), "2")

    def test_prelabel_closes_missing_tracks_and_does_not_reuse_their_ids(self):
        detection = Detection(
            0, "lane", "polyline", PixelMask({1, 2}),
            (0.0, 0.0, 1.0, 1.0), {},
        )
        reappeared = Detection(
            4, "lane", "polyline", PixelMask({1, 2}),
            (0.0, 0.0, 1.0, 1.0), {},
        )
        tracks = associate_tracks([detection, reappeared], 0.1, [0, 2, 4])
        self.assertEqual(sorted(tracks), [1, 2])
        self.assertTrue(tracks[1].states[-1]["outside"])
        self.assertEqual(tracks[1].states[-1]["frame"], 2)

    def test_mask2former_label_ids_match_issue_classes(self):
        result = class_ids({
            2: "Curb", 13: "Road", 14: "Service Lane",
            24: "Lane Marking - General", 48: "Traffic Light",
        })
        self.assertEqual(result["lane"], [24])
        self.assertEqual(result["drivable"], [13, 14])
        self.assertEqual(result["traffic_light"], [48])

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


if __name__ == "__main__":
    unittest.main()
