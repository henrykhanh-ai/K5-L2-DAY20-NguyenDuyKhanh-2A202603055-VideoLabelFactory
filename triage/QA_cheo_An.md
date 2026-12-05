# QA chéo của An (Reviewer R2) — clip của người khác

Đề lab (Task 6): Reviewer "kiểm chéo clip của người khác"; QA mẫu ≥ 60 nhãn từ clip riêng, kiểm bằng Phiếu QC 2. QA hiện có của Loan (`qc2_sheet.csv`, `decision.md`) chỉ phủ clip01 và clip04 của An. Bản này bổ sung mẫu từ clip của Loan, Quân, Khánh. Chi tiết từng shape: `triage/qc2_sheet_cheo_An.csv` (24 dòng).

## Cách lấy mẫu
- 4 clip: clip02_C07 (Loan), clip03_C03 (Quân), clip06_N6 (Loan), clip07_N5 (Khánh). Mỗi clip 6 shape, chọn luân phiên theo lớp, seed 20 (cùng seed với Loan).
- Tệp XML: bản nằm trong `cvat_export/` (clip06 dùng `team_clip06_N6_Loan_v1guideline.xml`, bản sau guideline v1; còn `team_clip06_N6_Loan.xml` là bản trước).
- Kiểm bằng ảnh frame 1280 px cắt từ `clips/main7/*.mp4` (ffmpeg 5 fps), vẽ XML lên ảnh, phóng to vùng shape. Không dùng ảnh gốc của CVAT.

## Kết quả (24 shape)

| Clip | Shape | PASS | Minor | Major | Chưa xác minh |
|---|---|---|---|---|---|
| clip02_C07 | 6 | 5 | 0 | 0 | 1 |
| clip03_C03 | 6 | 2 | 0 | 3 | 1 |
| clip06_N6 | 6 | 3 | 3 | 0 | 0 |
| clip07_N5 | 6 | 5 | 1 | 0 | 0 |
| **Tổng** | **24** | **15** | **4** | **3** | **2** |

Major (3): 
- clip03 T2 drivable `alternative` ở f2 và f23: giao lộ không có vạch làn liền (CR-G03-01).
- clip03 T10 f38: biển tròn xanh gạch chéo (hiệu lệnh) gán `supplementary`; v1 §1 là `mandatory`.

Minor (4): drivable bỏ phần xe ở mép đường (clip06 T2 f6, f21, f39; clip07 T11 f31). Mình xếp Minor vì xe nằm ở mép polygon, không phải lỗ giữa polygon; nếu nhóm đọc v1 "phủ cả phần bị xe che" nghiêm hơn thì có thể tính Major.

Chưa xác minh (2): clip02 T3 f46 (biển xanh có thể là đĩa tròn hoặc chữ nhật), clip03 T19 f29 (không thấy rõ vệt sơn ở độ phân giải 1280 px).

## Gộp với QA của Loan (60 shape, vòng 4, clip01 + clip04)

| | Mẫu | PASS | Minor | Major | Chưa xác minh | % Major |
|---|---|---|---|---|---|---|
| Loan (clip01, clip04) | 60 | 57 | 0 | 3 | 0 | 5,00 % |
| An (clip02, 03, 06, 07) | 24 | 15 | 4 | 3 | 2 | 12,5 % |
| **Gộp** | **84** | **72** | **4** | **6** | **2** | **7,14 %** |

Theo quy tắc quyết định (lỗi chính > 5 % số nhãn kiểm → Rework): gộp 84 shape ra **6/84 = 7,14 % > 5 %**, nghiêng về Rework. Nếu coach bác CR-G03-01 thì 2 shape `alternative` clip03 không còn là lỗi, Major còn 4/84 = 4,76 % (Hold).

## Hạn chế (cần nói rõ khi dùng số này)
- Mẫu chỉ 24 shape (6 mỗi clip), nhỏ; chênh lệch 1 shape đổi kết luận. Cần mẫu lớn hơn nếu muốn chốt chắc.
- Kiểm bằng mắt trên ảnh 1280 px, không phải ảnh gốc của CVAT; nhiều shape nhỏ (< 12 px) khó chắc chắn.
- Ba Major và 4 Minor dựa trên guideline v1 nháp (5 CR chờ coach). Quy ước Minor cho drivable bỏ xe ở mép là nhận định của An, chưa thống nhất với Loan.
- Mã lỗi cho drivable ghi "QCD (…)": Day 11 và Day 20 dùng mã QCD cho drivable nhưng repo không có bảng mã chi tiết, Loan hoặc Quân cần gán mã đúng.
- Không thay thế QA của Loan: số liệu gộp là đề xuất của An, `decision.md` (Hold, Major 3/60) vẫn là bản chính thức cho đến khi nhóm thống nhất.
