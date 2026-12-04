import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from cvat_video import (
    compare_annotations, hungarian_max, load_annotation, polygon_iou,
)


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


if __name__ == "__main__":
    unittest.main()
