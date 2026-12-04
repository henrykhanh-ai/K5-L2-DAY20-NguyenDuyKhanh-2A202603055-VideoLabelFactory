# Báo cáo T3c v5 (clip02_C07, clip06_N6) — bản kiểm cuối

Trạng thái: **chờ duyệt**, chưa phải bản chính thức. Không mở clip05 overlap hay annotation của thành viên khác. XML v4 đã bàn giao giữ nguyên. Backup trước khi sửa: `E:\Day20_data\backup_edits\T3c_192118\` (không đưa lên GitHub).

## 1. Coverage trực quan
- clip02_C07: 50/50 frame (idx0–49) xem trên ảnh gốc cạnh overlay (sheet 400×225/frame, 8 frame/sheet). Phóng to thêm: lane 212 idx28–39; lane 80 cả 50 frame (khung gần + khung đầu xa, polyline cũ xanh / mới đỏ); biển 209/210 idx20–49.
- clip06_N6: 50/50 frame xem cùng cách. Phóng to bảng 137 và tấm xanh nhỏ ở 16 frame (idx0,3,5,6,8,12,20,24,28,30,32,34,36,38,42,49), không phải cả 50 frame.
- Chi tiết từng frame: `T3c_frame_coverage.csv`. Giới hạn: sheet toàn cảnh độ phân giải thấp; chi tiết nhỏ chỉ kết luận ở các frame có phóng to.

## 2. Lane 212 (idx28–37)
- idx28–34: có một đoạn vạch đứt ngắn, đo khoảng 13–19 px (<20 px). idx35: khoảng 20–21 px.
- Guideline v0 §1 (bảng lớp) và §2: lane <20 px dài → `outside`; track bắt đầu ở frame đầu tiên đạt ngưỡng (quy tắc 3, 4). Nên track bắt đầu idx35, không back-fill.
- Ba shape mới idx35–37 (polyline dài 21/23/24 px) bám vạch thật trong ảnh phóng to 6×, lệch dưới ~2 px, trong dung sai 5 px.
- Chưa chắc: sai số đo ±1–2 px nên ranh giới idx34/idx35 có thể lệch 1 frame → edge case (xem EC).

## 3. Lane 80 sau RDP (50 frame)
- Số điểm: 3795 → 317 (4–9 điểm/frame). Có frame chỉ 4 điểm, chấp nhận theo yêu cầu.
- So với polyline cũ (v4): lệch tối đa 1,47 px, trung bình 0,26 px. Đây là sai lệch so với polyline cũ, **không** phải so với vạch thật.
- So với vạch thật (xem bằng mắt, cũ và mới chồng nhau): khung gần đáy ảnh polyline nằm giữa hai nét vàng ở cả 50 frame. Phía đầu xa, ở nhiều frame (rõ nhất idx35–49) điểm cuối nằm cạnh vạch nơi vạch mờ dần; lệch ước lượng vài px, đã có từ v4. Tôi không đo được định lượng đáng tin so với vạch thật (thử bằng mặt nạ màu vàng nhưng nhiễu, không dùng). Điểm đầu (y=719) và điểm cuối thay đổi liên tục giữa các frame, không có nhảy bất thường.
- Cả 50 frame đều là keyframe nên không có nội suy phải kiểm.
- **Phát hiện chưa sửa:** idx32, polyline dừng ở y=664 ngay trên khe co giãn kim loại, trong khi vạch vàng thấy lại dưới khe (≈y688–719); các frame khác đều bắt đầu ở y=719. Có từ v4, không do RDP. Không sửa vì guideline không có quy tắc cho vạch bị khe cắt; đã ghi edge case.

## 4. Biển 209 (không-vào đỏ) và 210 (xanh), idx37–49
Quy tắc guideline v0 liên quan:
- §1: "Box sát mép tấm biển cao ≥ 8 px, không gồm cột."
- §2 quy tắc 3: "`outside` ở frame đầu tiên vật … nhỏ dưới ngưỡng vì ở xa (đèn, biển < 8 px cao …)".
- §2 quy tắc 4: "Bắt đầu track. Ở frame đầu tiên vật đạt ngưỡng".
- Nội suy chỉ được nêu cho đoạn **bị che** (quy tắc 2). **Không có quy tắc nào cho phép giữ nhãn bằng nội suy khi đo <8 px.** Việc tôi nội suy box 210 ở idx46 và idx48 là cách gán tạm của tôi, không có căn cứ guideline; ghi edge case chờ Khánh, không khẳng định đã đúng.

Chiều cao vật = ước lượng bằng độ rộng nửa-cực-đại của cột pixel đỏ/xanh, sai số ±2 px. Box cũ = v4; box mới = v5. occluded = false ở mọi frame.

| idx | Cao vật 209 | Box 209 cũ→mới | Cao vật 210 | Box 210 cũ→mới | outside (v5) | Căn cứ | Chắc chắn |
|---|---|---|---|---|---|---|---|
| 37 | 6 | 12 → bỏ | 4 | 12 → bỏ | có | <8 px, quy tắc 3 | Cao |
| 38 | 6 | 13 → bỏ | 4 | 13 → bỏ | có | như trên | Cao |
| 39 | 6 | 9 → bỏ | 6 | 9 → bỏ | có | như trên | Trung bình |
| 40 | 6 | 9,2 → bỏ | 6 | 9,1 → bỏ | có | như trên | Trung bình |
| 41 | 6 | 9,4 → bỏ | 4 | 9,2 → bỏ | có | như trên | Trung bình |
| 42 | 6 | 9,6 → bỏ | 6 | 9,3 → bỏ | có | như trên | Trung bình-thấp |
| 43 | 6 | 9,8 → bỏ | 6 | 9,4 → bỏ | có | như trên | Trung bình-thấp |
| 44 | 6 | 10 → bỏ | 6 | 9,5 → bỏ | có | như trên | Thấp (sát ngưỡng nếu cộng sai số) |
| 45 | 8 | 10,2 → 8 | 8 | 9,6 → 8 | không | đạt 8 px, quy tắc 4 | Thấp (đúng ngưỡng) |
| 46 | 8 | 10,4 → 8 | 6 | 9,7 → 8 (nội suy) | không | 209: đạt; 210: **đo 6 px, giữ tạm, không có quy tắc** | 209 thấp; 210 rất thấp → EC |
| 47 | 8 | 10,6 → 8 | 8 | 9,8 → 8 | không | đạt 8 px | Thấp |
| 48 | 8 | 10,8 → 8 | 6 | 9,9 → 8 (nội suy) | không | như idx46 | 210 rất thấp → EC |
| 49 | 8 | 11 → 8 | 8 | 10 → 8 | không | đạt 8 px | Thấp |

Kết luận: các box v4 lớn hơn vật 2–5 px và box 210 idx37–38 lệch xuống cột, nên không giữ nguyên được. Nhưng ranh giới 8 px nằm trong sai số đo, nên quyết định bỏ idx37–44 (nhất là idx41–44) và giữ idx45–49 **chưa chắc chắn**; đã ghi edge case. Nếu duyệt thấy ranh giới này quá rủi ro, khôi phục từ backup T3c_192118 rồi chờ Khánh.

## 5. Clip06: bảng 137 và tấm xanh nhỏ
- Track 137 (CVAT): bảng "ĐƯỜNG HÀN THUYÊN", box cao ≈43–47 px, group=information, facing=front, đủ 50 frame, vượt ngưỡng 8 px.
- Tấm xanh nhỏ dưới bảng (cùng cột): cũng là bảng tên đường, "ĐƯỜNG …" (dòng sau không đọc chắc). Cao ≈31 px idx0, ≈20 px idx3; từ idx4–5 chỉ thấy cạnh mỏng bị cây che. Chưa có track.
- Guideline v0 không nói biển tên đường có phải traffic_sign không (chỉ: theo QCVN 41, chưa đủ bằng chứng = `other`). Không mở rộng định nghĩa: giữ nguyên annotation (137 có, tấm nhỏ không), đặt câu hỏi nhất quán cho cả hai tấm (EC + ứng viên T5b số 7). **Hiện trạng chưa nhất quán và đã được ghi rõ.**
- clip06 không có thay đổi annotation so với v4 → không có XML mới, không commit XML clip06.

## 6. T5b draft
Đã sửa 3 ứng viên A/B/C (số 6, 7, 8): bỏ mô tả phỏng đoán về track 126; C chỉ bám track 124 và EC hiện có. Không mã CR, không triage, không đánh dấu duyệt. Ý kiến Quân ở A không tính là bằng chứng bất đồng giữa annotator.

## 7. QC (v5 hiện tại, annotation không đổi so với lần kiểm trước)
- check_guideline_v0: clip02 LỖI=0, CẦN-XEM=3 (vào/ra ảnh track 2, 3, 4); clip06 LỖI=0, CẦN-XEM=0.
- check_tracks (b286d69): giữ các cờ QCV-22 (clip02 position, camera lệch tâm) và QCV-23 (clip06), không khác v4. Là cờ heuristic cần xác nhận, không sửa để qua script.
- XML clip02 v5: 5 track, SHA-256 bản gốc `6f29833ac67278104fdeec8f19ce0d2bf8bf6f9b6c260ecffa35dcc37a6d04a8`; bản đã sanitize (cho GitHub): xem `github_stage_T3c_candidate/cvat_export/team_clip02_C07_Loan.xml`.

## 8. Danh sách file GitHub (sau khi duyệt)
Thay thế:
- `cvat_export/team_clip02_C07_Loan.xml` ← `github_stage_T3c_candidate/cvat_export/team_clip02_C07_Loan.xml`
- `loan_review/EC_Loan_team_format.csv` ← bản trong candidate (15 hàng)
Thêm mới:
- `loan_review/T3c_REPORT.md`, `loan_review/T3c_frame_coverage.csv`
Không đổi: `cvat_export/team_clip05_N4_Loan.xml`, `cvat_export/team_clip06_N6_Loan.xml`. Không đưa `*_v5_pending.xml`, backup, ảnh crop, T5a/T5b/T6d lên GitHub.
Lưu ý: `loan_review/FINAL_QC_REPORT_v4.md` còn số liệu của clip02 v4 (số keyframe lane/sign); chưa sửa, cân nhắc ghi chú tham chiếu T3c_REPORT.md.

## 9. Quyết định freeze (Loan)
Giữ lane 212 từ idx35 và RDP lane 80; không rollback toàn bộ v5. Lane 80 idx32 và phần đầu xa được ghi nhận (mục 3, EC) nhưng chưa sửa. Nội suy box 210 idx46/48 **không** được coi là hợp lệ (guideline chưa có ngoại lệ dưới 8 px) — chờ Khánh. clip06 giữ nguyên chờ quyết định về hai bảng tên đường. Không mở/sửa clip05 overlap. Phương án sửa riêng 209/210 đã chuẩn bị nhưng chưa chạy (nằm ngoài repo).

## 10. Còn chờ Khánh xác nhận (chưa quyết định, không coi là đã đúng)
1. **Ngưỡng 8 px của biển 209/210 (clip02, idx37–49):** guideline v0 không có ngoại lệ dưới 8 px và không nói cách đo chiều cao trên video mờ. Box 210 idx46/48 được nội suy (đo 6 px) chỉ là cách gán tạm; idx41–44 sát ngưỡng nên việc bỏ các frame này chưa chắc chắn.
2. **Bảng tên đường (clip06):** biển tên đường có phải `traffic_sign` không. Hiện 137 có track, tấm xanh nhỏ dưới nó không có; cần áp dụng nhất quán cho cả hai tấm.
3. Lane 212: cách đo ngưỡng 20 px (ranh giới idx34/idx35).
4. Lane 80: nối polyline idx32 qua khe co giãn tới đáy ảnh hay không; lệch ở đầu xa.
5. Chọn bản clip02 chính thức: v4 hay candidate v5 này.
Phương án sửa riêng hai track 209/210 đã chuẩn bị (ngoài repo), áp dụng nếu Khánh yêu cầu.
