# FINAL QC REPORT v4 — Round 1 phần Loan (2026-12-04)
Frame: CVAT index 0–49 (overlay = index+1). Nhãn: 4 lớp lane, drivable, traffic_light, traffic_sign. Trạng thái: **chờ Loan duyệt 7 ca, chưa phải bản chính thức**.

## 1. File
| clip | Job | XML pending | track | tên file chính thức (sau khi duyệt) |
|---|---|---|---|---|
| clip05_N4 | 39 | team_clip05_N4_Loan_v4_pending.xml | 16: 3 lane, 1 drivable, 8 sign, 4 light | team_clip05_N4_Loan.xml |
| clip02_C07 | 40 | team_clip02_C07_Loan_v4_pending.xml | 5: 2 lane, 1 drivable, 2 sign | team_clip02_C07_Loan.xml |
| clip06_N6 | 41 | team_clip06_N6_Loan_v4_pending.xml | 4: 1 drivable, 3 sign | team_clip06_N6_Loan.xml |
Cả ba: CVAT for video 1.1, 50 frame, frame 0–49. Baseline và backup giữ nguyên ở máy cá nhân (không đưa lên GitHub).

## 2. Thay đổi so với v3
- clip02: position lane 80 = L1 và 212 = R1 suốt idx38–49 (v3: 80 L2, 212 L1→R1). Đối chiếu vai trò theo làn ego.
- clip06: drivable 131 idx16, 17, 19 đã lấp (v3 còn thiếu). Chỉ thêm vùng nằm trong nối-theo-hàng và được polygon 131 frame lân cận (±2) phủ; đảo cỏ, vỉa hè giữ nguyên; xem lại overlay idx15–20.
- clip05: không sửa nhãn. Đã kiểm lại 211/213, 40/41, 204/23, 9 trên ảnh; giữ nguyên.
Mọi sửa đều ghi trong `edits_log.jsonl` kèm backup trước khi sửa.

## 3. Hậu kiểm 7 ca
Xem `LOAN_REVIEW_LIST.md` (ảnh, track, quy tắc, đề xuất, mức chắc chắn). Ca còn chắc chắn thấp: 7 (phạm vi biển 124, hỏi Khánh), 4 (không thêm alternative, ghi edge case).

## 4. QC
`check_guideline_v0.py` (phần Loan): LỖI=0 cả ba; CẦN-XEM clip02=3, clip05=15, clip06=0 (vào/ra ảnh, đã xem ảnh).
`check_tracks.py` **mới** (origin/main b286d69): chạy được; clip05 có 2 cờ QCV-21 [major] (211/213 "no visible shapes") + QCV-22 position theo tâm ảnh cho 80/212 và 40/41. **Không PASS**; xung đột cách hiểu với guideline, chi tiết `QC_SCRIPT_NOTE.md`, `warning_review.csv`.
`check_tracks.py` cũ (af434b4): chạy được, chỉ cờ QCV-22/23/24 [review].
Acceptance: **NOT VALIDATED**, không đưa số.

## 5. Phân loại cảnh báo (tóm tắt, chi tiết `warning_review.csv`)
- Đã sửa: position 80/212, drivable 131 idx16/17/19, drivable 9, lane 40/78, position 40/41.
- Hợp lệ theo guideline: vào/ra ảnh (209/210, clip05 14 track, clip06 sign), không outside cuối clip, đổi màu 204/23, centroid nhảy của drivable.
- Cần Loan/Khánh quyết định: QCV-21 major 211/213; QCV-22 thứ tự tâm hình 80/212 và 40/41; ca 4 và 7.
Không có cảnh báo nào được "làm sạch" bằng cách xóa nhãn hay sửa script.

## 6. Mức độ kiểm tra (trung thực)
PASS 1 (ảnh gốc) và PASS 2 (overlay) đủ 50 frame mỗi clip, ghi riêng ở `review_coverage.csv`. PASS 1 xem contact sheet 0.31× kèm crop 2–4× ở vùng trọng điểm; vật nhỏ xa <15 px không soi từng cái nên không thể cam kết không sót. Lượt này xem lại có chọn lọc sau sửa (clip02 idx35–49, clip06 idx15–20, clip05 các ca 2/3/5), không xem lại toàn bộ 150 frame.

## 7. Chưa làm / chờ nhóm
Export chính thức chờ duyệt. T5a/T5b/T6d: chưa có IAA v0, guideline v1, team-gold, Round 2; chỉ chuẩn bị mẫu trong `prep_task5_6/`. Không mở annotation overlap của thành viên khác.

---
**Ghi chú sau T3c (2026-12-04):** clip02_C07 có candidate mới sau review T3c của Quân (lane 212 nối thêm idx35–37, lane 80 đơn giản hóa RDP, hai biển 209/210 chỉnh theo chiều cao nhìn thấy). Candidate chờ duyệt, chưa phải bản chính thức; chi tiết xem `T3c_REPORT.md`. Số liệu trong báo cáo v4 ở trên là số liệu lịch sử của bản v4 và không được sửa. clip06_N6 và clip05_N4 không đổi.
