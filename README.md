# K5-L2 Day 20 · Xưởng nhãn video Road/SVM (lab nhóm)

Nhóm: Khánh (repo) · An (cắt video) · Loan (thu thập video) · Quân (script) · …
Theo dõi tiến độ: Google Sheet nội bộ của nhóm.

## Gói nộp
| File / thư mục | Nội dung |
|---|---|
| `guideline_v0.pdf`, `guideline_v1.pdf`, `changelog.md` | Guideline trước/sau triage; mỗi dòng changelog trỏ ID form CR-… |
| `cvat_export/` | CVAT video 1.1 từng clip; overlap clip: mỗi annotator 1 file + 1 team-gold (`team_clip_annotator.xml`) |
| `iaa_report.md` | Đồng thuận v0 và v1: F1, lệch polyline, kappa, ID switch, flicker |
| `prelabel_report.md` | Model, accept / edit / delete / missed, 3 điểm model bỏ sót |
| `edge_cases.csv` | ≥ 5 ca + ID các form đề xuất (≥ 3) |
| `qc2_sheet.csv`, `decision.md` | QA ≥ 60 nhãn; memo Release / Hold / Rework |
| `present.pdf` | 5 slide |
| `scripts/` | Script nhóm tự viết (Quân) |
| `slides/CREDITS.md` | Nguồn video |

Video thô và ảnh cắt từ video không commit vào repo (xem `.gitignore`).

## Chạy scripts (Quân)

Các script dùng Python 3, thư viện chuẩn, và file export CVAT video 1.1:

```powershell
python scripts/prelabel_acceptance.py .\cvat_export\prelabel.xml .\cvat_export\corrected.xml --output .\prelabel_tracks.csv
python scripts/iaa_video.py .\cvat_export\annotator_a.xml .\cvat_export\annotator_b.xml --report .\iaa_report.md --json .\iaa_metrics.json
python scripts/check_tracks.py .\cvat_export\annotator.xml --frames 200
python scripts/gold_compare.py .\cvat_export\annotator.xml .\cvat_export\team_gold.xml --qc .\qc2_sheet.csv --sample-count 60
python -m unittest discover -s scripts -p "test_*.py" -v
```

`iaa_video.py` so sánh box/polygon theo IoU ≥ 0.5 và polyline theo độ lệch ≤ 5 px.
ID mapping disagreement và attribute transitions là chỉ số rà soát, không thể tự
xác nhận ID switch/flicker thật nếu thiếu nhãn sự kiện và kiểm chứng bằng video.
`check_tracks.py` cũng đưa cảnh báo để người review xác nhận, không tự kết luận lỗi.
Đọc `--help` trước khi chạy với dữ liệu thật.
