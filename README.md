# K5-L2 Day 20 · Xưởng nhãn video Road/SVM (lab nhóm)

Nhóm: Khánh (repo, guideline) · An (thu thập + cắt clip) · Loan · Quân (script)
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
| `slides/CREDITS.md` | Nguồn 9 clip (CC BY) và giấy phép |

Video thô và ảnh cắt từ video không commit vào repo (xem `.gitignore`).

## Chạy scripts (Quân)

Các script CVAT dùng Python 3 và thư viện chuẩn; tạo/kiểm clip cần ffmpeg/ffprobe.
Riêng pre-label dùng thêm dependencies ở phần Task 2:

```powershell
python scripts/make_clips.py .\sources.csv .\clips --count 10 --frames 50 --fps 5 --width 1280 --report .\dataset_report.json
python scripts/make_clips.py .\sources.csv .\clips --count 10 --frames 50 --fps 5 --width 1280 --check-only
python scripts/prelabel_acceptance.py .\cvat_export\prelabel.xml .\cvat_export\corrected.xml --output .\prelabel_tracks.csv
python scripts/iaa_video.py .\cvat_export\annotator_a.xml .\cvat_export\annotator_b.xml --report .\iaa_report.md --json .\iaa_metrics.json
python scripts/check_tracks.py .\cvat_export\annotator.xml --frames 200
python scripts/gold_compare.py .\cvat_export\annotator.xml .\cvat_export\team_gold.xml --qc .\qc2_sheet.csv --sample-count 60
python scripts/prelabel_video.py .\frames\clip_01 --output .\cvat_export\team_clip_01_prelabel.xml --run-report .\prelabel_run.json
python -m unittest discover -s scripts -p "test_*.py" -v
```

`iaa_video.py` so sánh box/polygon theo IoU ≥ 0.5 và polyline theo độ lệch ≤ 5 px.
ID mapping disagreement và attribute transitions là chỉ số rà soát, không thể tự
xác nhận ID switch/flicker thật nếu thiếu nhãn sự kiện và kiểm chứng bằng video.
`check_tracks.py` cũng đưa cảnh báo để người review xác nhận, không tự kết luận lỗi.
Đọc `--help` trước khi chạy với dữ liệu thật.

`make_clips.py` đọc từng dòng `sources.csv` (cột đường dẫn video như `video_path`,
cùng `source` và `license`; có thể thêm `start_seconds`), dùng ffprobe/ffmpeg để tạo
10 clip mặc định; mỗi clip có 50 frame ở 5 fps và rộng 1280 px. Mỗi clip có thư mục
frame đặt tên/thứ tự chuẩn và
contact sheet 5×4 lấy mẫu 20 frame. `--check-only` dùng lại ở Task 6 để kiểm tra số
frame trong cả video và thư mục ảnh, độ rộng từng frame, tên/thứ tự, contact sheet
và SHA-256 trùng lặp. Cảnh báo frame trùng cần được người làm lab xem lại; script chỉ
kiểm tra metadata nguồn/giấy phép có giá trị, không xác minh quyền sử dụng thay cho
người dùng.

### Task 2 pre-label

`prelabel_video.py` nhận một thư mục ảnh frame, sắp xếp theo tên tự nhiên, chạy
Mask2Former Mapillary Vistas ở mỗi frame thứ 5, gán ID track qua các keyframe,
rồi mặc định dùng SAM 2.1 để lan mask. Đầu ra là XML CVAT video 1.1; `--run-report`
ghi model, class IDs, ngưỡng và thời gian chạy. Dùng `--no-sam2` nếu cần chỉ tạo
keyframe để CVAT nội suy.

PyTorch CUDA cần được cài theo hướng dẫn tương ứng với máy trước khi cài
`requirements-prelabel.txt`. Ví dụ:

```powershell
python -m pip install -r requirements-prelabel.txt
```

Mask2Former/SAM 2.1 bản large cần GPU đáng kể; nếu hết VRAM, chạy trên máy coach
hoặc dùng `--device cpu` (sẽ chậm). Thuộc tính không suy ra đáng tin cậy từ semantic
mask sẽ nhận giá trị mặc định trong script/config; phải review và sửa pre-label
trong CVAT. Không dùng thẳng kết quả model làm nhãn gold.
