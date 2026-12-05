# T6d_final: QA nghiệm thu toàn lô (7 clip) — Loan, G03, 2026-12-05

Nguồn: origin/main 2847a7c (đã fetch, không có commit mới hơn). Số liệu: `qa_results.csv` (= `qc2_sheet.csv` ở gốc repo), `summary_stats.txt` (chạy `scripts_loan/summarize_lot_qa.py`), mẫu: `sample_list_seed20.csv`, phiên bản XML: `lot_manifest.csv`.

## 1. Tài liệu dùng và mã lỗi
- Đã đọc: Lab_Day_20.html (mục 7: QCV-21…24, QCD-25…27, quy tắc quyết định, mẫu memo 5 dòng), guideline_v1.md, changelog.md, iaa_v1/IAA_v1_report.md (f49c7eb), QC1 trong 3 phiếu Day 11 của Khánh.
- **Còn thiếu: định nghĩa QC2-13…QC2-20.** Lab chỉ ghi "giữ nguyên QC1-01…12 (Day 11) và QC2-13…20 (Day 20)", không nêu nội dung; không có trong slide Day 20 đã tải (Trustworthy data, Safety, data-mining), repo hay Downloads. Xin Khánh/coach: phiếu QC 2 gốc hoặc slide Day 20 có bảng QC2-13…20. Không tự đặt mã; các mã dùng trong lượt này: QC1-07/08/09 (Day 11, tên rút gọn lấy từ phiếu QC1 của Khánh, nội dung đầy đủ từ qc_severity_road_v1.0.md vẫn chưa có trong tay) và QCV-24 (Lab). Mức độ: QC1-07, QC1-09 = chính; QC1-08 = nặng khi sai màu trên đèn hướng về xe; QCV-24 = chính.
- **Phiếu QC1 / định nghĩa đầy đủ QC1-xx:** tên và mức lấy từ phiếu Khánh gửi Loan (Downloads), chưa đối chiếu file gốc qc_severity_road_v1.0.md.

## 2. Phiên bản XML được nghiệm thu (xem lot_manifest.csv)
| clip | XML | commit | người gán | ghi chú |
|---|---|---|---|---|
| clip01_C01 | team_clip01_C01_An.xml | 3e550c4 | An | chưa rà theo v1 |
| clip02_C07 | team_clip02_C07_Loan.xml | 29d808b | Loan | bản T3c (Quân rà); chưa thấy ghi nhận duyệt chính thức |
| clip03_C03 | team_clip03_C03_Quan.xml | 038b073 | Quân | Khánh push bản sửa (1 direct + 1 alternative) |
| clip04_N2 | team_clip04_N2_An.xml | 84d7a5c | An | An tự sửa theo v1 |
| clip05_N4 | **team_clip05_N4_gold.xml** | 9018b6c | An chốt gold (nền R2 Khánh) | **một bản duy nhất**; R2_Khanh (70c9520) và R2_Quan (f49c7eb) là đầu vào của gold, không đưa vào lô |
| clip06_N6 | team_clip06_N6_Loan_v1guideline.xml | 2a23ace | Loan | bản v1; file Loan.xml là R1 |
| clip07_N5 | team_clip07_N5_Khanh.xml | 038b073 | Khánh | |

Chọn gold cho clip05 vì Lab coi team-gold là bản bàn giao của overlap clip. **Cần Khánh/Quân xác nhận** nếu muốn nghiệm thu R2_Khanh hoặc R2_Quan thay thế (script chạy lại được: đổi `LOT` trong `sample_lot_qa.py`, mẫu clip05 sẽ khác). Tài khoản git → người: suy ra từ nội dung commit (JakeNguyen99 = Quân, nguyenthithuyan091005-svg = An, Henry Khanh = Khánh, panii273 = Loan), chưa xác minh.

## 3. Mẫu
Chi tiết `sampling_method.md`. 63 shape = 9/clip (đủ dữ liệu ở cả 7 clip), seed 20, SHA-256 danh sách `497aa244035b4944…`, lưu trước khi xem nhãn. Phân bổ lớp trong clip: tối thiểu 1 shape/lớp, phần còn lại theo số track; tối đa 3 shape/track; frame cân ở 3 phần của clip.

| clip | quần thể (shape) | mẫu | lane | drivable | traffic_light | traffic_sign | track khác nhau |
|---|---|---|---|---|---|---|---|
| clip01 | 250 | 9 | 5 | 4 | 0 | 0 | 5/5 |
| clip02 | 125 | 9 | 4 | 2 | 0 | 3 | 5/5 |
| clip03 | 450 | 9 | 3 | 1 | 3 | 2 | 9/25 |
| clip04 | 472 | 9 | 0 | 1 | 2 | 6 | 9/29 |
| clip05 | 378 | 9 | 2 | 1 | 2 | 4 | 9/19 |
| clip06 | 209 | 9 | 0 | 2 | 0 | 7 | 5/5 |
| clip07 | 638 | 9 | 0 | 2 | 4 | 3 | 9/13 |

## 4. Kết quả (63 mẫu)
| | số shape | tỷ lệ |
|---|---|---|
| PASS | 50 | 79,37% |
| Minor | 0 | 0 |
| **Major độc lập** | 5 | 7,94% |
| Major chờ CR (chỉ là lỗi nếu coach duyệt CR-G03-01) | 4 | 6,35% |
| **Severe** | 1 | 1,59% |
| Chưa xác minh | 3 | 4,76% |

Major độc lập 5/63 = 7,94% (Wilson 95%: 3,4–17,3%); nếu coach duyệt CR-G03-01: 9/63 = 14,29%; kịch bản xấu nhất (3 chưa xác minh đều là Major): 12/63 = 19,05%. Track lỗi: 6 track (Major/Severe độc lập) + 2 track chờ CR trong 51 track khác nhau của mẫu.

**Theo clip** (Major độc lập / chờ CR / Severe / chưa xác minh): clip01 0/4/0/0 · clip02 0/0/0/0 · clip03 2/0/1/1 · clip04 0/0/0/0 · clip05 0/0/0/1 · clip06 1/0/0/0 · clip07 2/0/0/1.
**Theo người gán:** An (clip01, 04, 05; 27 mẫu): 4 chờ CR, 1 chưa xác minh · Loan (clip02, 06; 18): 1 Major · Quân (clip03; 9): 2 Major, 1 Severe, 1 chưa xác minh · Khánh (clip07; 9): 2 Major, 1 chưa xác minh.
**Theo lớp:** lane 14 mẫu (2 chưa xác minh) · drivable 13 (3 Major, 4 chờ CR, 1 chưa xác minh) · traffic_light 11 (1 Severe) · traffic_sign 25 (2 Major).
**Theo mã:** QC1-07 ×3 Major + ×4 chờ CR · QC1-09 ×1 Major · QCV-24 ×1 Major · QC1-08 ×1 Severe. Không dùng QC1-08 làm mã mặc định; 50 shape PASS không gán mã.

Chi tiết từng shape (bằng chứng, frame, mã) ở `qa_results.csv`. Các lỗi:
- **Severe** — LOT-S023 clip03 T4 f1: đèn thẳng facing=front gán green nhưng ba bóng đều tối (zoom 5×); đèn bên cạnh mới có mũi tên xanh sáng.
- Major — S019 (clip03), S047 (clip06), S055 (clip07): biên drivable `direct` lõm quanh xe ("không khoét lỗ quanh xe khác", có ở cả v0 và v1). S027 (clip03): biển tròn xanh có mũi tên gán `supplementary` thay vì `mandatory`. S063 (clip07): biển bị người đi xe máy che hoàn toàn nhưng `occluded=0`.
- Chờ CR — S001–S004 (clip01): direct chỉ phủ làn ego và `alternative` tách làn bằng vạch **đứt**; hợp lệ theo v0 nhưng v1 (CR-G03-01) yêu cầu direct phủ toàn phần đường cùng chiều.
- Chưa xác minh — S022 (clip03 T22 f42: không thấy vệt sơn ở vị trí polyline), S038 (clip05 T13 f33: vạch bị taxi che), S056 (clip07 T12 f9: alternative hình bất thường). Cần xem video/frame lân cận.

## 5. Giới hạn suy rộng (không phải kiểm toàn bộ dataset)
- 63/2.522 shape (2,5%), mẫu chùm theo track (51 track khác nhau trên 101 track); khoảng tin cậy rộng. Clip nhỏ (clip02: 125 shape) có trọng số mẫu lớn hơn thực tế.
- Ước lượng có trọng số theo quy mô clip (mỗi clip 9 mẫu, trọng số theo số shape): Major độc lập ≈ 10,5%, Major + chờ CR ≈ 14,9%, Severe ≈ 2,0%. Chỉ là ước lượng thô.
- **False negative:** mẫu shape hiện có không phát hiện nhãn thiếu. Lượt này chỉ xem thêm ngữ cảnh toàn cảnh của các frame chứa mẫu; **chưa** quét từng frame từng clip tìm vật thiếu, nên chưa có số liệu false negative.
- Lỗi đo bằng mắt trên đường vạch mảnh dễ sai (tôi đã sai ở S012/S013 rồi sửa bằng số đo `lane_offset.py`); kết luận lane dựa trên số đo ngang median ≤ 3,9 px cho lane xiên.
- Lỗi ngoài mẫu (T7 f46 clip04…) của vòng trước không đưa vào số liệu lô này.
- clip03 và clip07: ảnh trích từ clip mp4 (main7) bằng `extract_frames_from_clip.py`; phương pháp này đã đối chiếu **khớp từng pixel 250/250 frame** với PNG nhóm ở clip01, 02, 04, 05, 06. Khánh sẽ gửi ảnh Drive; khi có ảnh, chạy so SHA-256 với `E:/Day20_data/frames/clip03_C03` và `clip07_N5`. Chưa có ảnh Drive nên chưa gọi là đã đối chiếu.

## 6. QCD (cấp dữ liệu)
- QCD-25: sources.csv có 7/7 dòng với nguồn + giấy phép CC BY 3.0 (ghi "YouTube metadata yt-dlp"); `recorded_date` trống; chưa xác minh trên trang gốc.
- QCD-26: chưa có ảnh nào trong lượt này đưa lên repo. `triage/evidence/*.png` (9 ảnh) đã nằm trong repo từ trước; **chưa kiểm** biển số/mặt người đã làm mờ chưa; cần kiểm trước khi nộp (không tự xóa/sửa).
- QCD-27: mỗi clip đúng 50 frame, rộng 1280 px, tên `clipXX_YYY_NNN.png` đúng thứ tự, 0 frame trùng (kiểm 350 frame). Lệch khuôn Lab (20 frame/clip, 10 clip) — chỉ clip01 ghi lệch trong sources.csv; cần xác nhận với coach.

## 7. IAA v1 (đối chiếu, báo cáo f49c7eb, không có commit mới hơn)
Đúng cặp Khánh–Quân (R2 độc lập) so cùng cặp ở v0: F1 0,297 → 0,740; drivable 0 → 1,000; lane 0,153 → 0,220; đèn 0,882 → 0,842; biển 0,339 → 0,776; κ color 0,326 → 0,827; κ group 0,125 → 0,428; κ facing 1,000 → 0,498; ID disagreement 1 → 0. Không so với F1 trung bình 6 cặp v0 (0,461). Gold chưa phải cặp độc lập.

## 8. Trạng thái Form CR (theo Khánh: tab Form hiện chỉ có CR-04 và CR-06)
| lớp trạng thái | nội dung |
|---|---|
| Mã CR đã được cấp (changelog.md) | CR-G03-01…05 (Khánh cấp mã); CR-G03-06 có dòng trong changelog (màu vạch lane mòn) |
| Đề xuất đã soạn | F1–F5 (`triage/T5b_forms_READY.*`, trạng thái "chưa gửi" ở commit 2a23ace) và nháp 6 trong `guideline/cr_drafts.md` |
| Form đã gửi (có trong tab Form) | chỉ CR-04 và CR-06 theo thông báo của Khánh; **chưa xác minh người gửi** (không mặc định CR-06 là của Loan), chưa đọc được Google Sheet |
| Coach đã duyệt | chưa có kết quả nào |
Không ghi "5 form đã gửi". Không gửi lại form, không tạo CR mới. Lab yêu cầu ≥ 3 form và ≥ 1 form được duyệt: hiện mới 2 form trên tab, 0 duyệt.

## 9. Quyết định
**Rework.** Quy tắc Lab theo thứ tự: (1) mẫu ≥ 60 ✓ (63); (2) có 1 lỗi nặng (S023) → Rework. Dù bỏ lỗi nặng, lỗi chính độc lập 7,94% > 5% → Rework (bước 3). Bước 4 (Hold do CR chờ coach) không còn tác dụng vì Rework đã kích hoạt trước. Điều kiện để lên lại: sửa T4 clip03, 3 biên drivable, S027, S063; xem 3 shape chưa xác minh; chờ coach cho CR-G03-01; QA lại bằng mẫu mới (không lấy lại mẫu cũ cho đẹp). Lịch sử 4 vòng QA clip01/04 (vòng 4: 57 PASS/3 Major/60 → Hold) giữ riêng ở `loan_review/history/` và `qc2_sheet_mau1_vong1-4.csv`; kết quả đó không còn đại diện cả lô.
