# 7 ca cuối Round 1 — để Loan duyệt (bản v4, 2026-12-04)

Quy ước: mọi số frame là **CVAT index 0–49**. Ảnh overlay đánh số index+1 (xem `FRAME_CONVENTION.md`).
Ảnh nằm trong ảnh crop (giữ ngoài repo, chia sẻ qua ổ chung). "Mức chắc chắn" là đánh giá của Claude dựa trên ảnh, không phải kết luận cuối.
XML chờ duyệt: `team_clip02_C07_Loan_v4_pending.xml`, `team_clip05_N4_Loan_v4_pending.xml`, `team_clip06_N6_Loan_v4_pending.xml`.

| # | Clip / track / index | Ảnh | Quy tắc guideline v0 | Phương án đề xuất (đang áp dụng trong v4) | Chắc chắn | Cần ai |
|---|---|---|---|---|---|---|
| 1 | clip02_C07 · lane 80 (vàng đôi), 212 (trắng đứt) · idx38–49 | `01c_…roles…`, `01_…`, `01b_…` | L1/R1 = hai vạch sát hai bên làn xe đang đi; mốc điểm gần đáy ảnh nhất so với x=640; camera lệch tâm → edge case | **Đã đổi so với v3:** 80=L1, 212=R1 suốt idx38–49, không đổi position. Làn ego nằm giữa vàng đôi (trái) và trắng đứt (phải). Điểm thấp nhất của 212 chỉ ở y=513–562, x=630–645 (xa, sát x=640) nên mốc x=640 không đáng tin | Trung bình–cao | Loan |
| 2 | clip05_N4 · traffic_light 211, 213 · idx32–35 | `02_…` | Một track = một cụm; mặt sau `facing=back, color=unknown`; che một phần → `occluded` (mục 2) | Giữ 2 track: 211 = đầu đèn nghiêng phía trên, 213 = cụm 3 đèn thẳng phía dưới; có khe giữa, hình dạng khác nhau. Box sát phần thấy, `type=vehicle`, outside ở idx36 | Cao (là hai cụm); trung bình (box phần thấy) | Loan; Khánh/Quân về cờ QCV-21 |
| 3 | clip05_N4 · lane 40, 41 (78 đã xóa) · idx18–49 | `03_…`, `03b_…` | Position đổi chỉ khi điểm đáy sang hẳn nửa kia; vạch đứt = một polyline | 40 và 78 cũ là cùng một vạch đứt (78 là polyline đứng yên lặp lại ở idx46–48, 40 bị đứt giả ở idx41–44). Đã đo lại từng nét, nối 40 tới idx49, xóa 78. 40=R1 (sát phải làn ego), 41=R2 suốt đời track; 30 (vàng) là vạch trái ở idx22–28 | Cao (cùng vạch); trung bình–cao (R1/R2) | Loan |
| 4 | clip05_N4 · drivable 9 · idx0–49 | — (xem overlay idx18, 27, 42) | Một `direct` + tối đa 1 `alternative` mỗi bên nếu là làn cùng chiều kề bên rõ ràng | **Giữ nguyên, không thêm polygon.** Giao lộ rộng, idx0–16 không có vạch; từ idx17 chỉ có 40/41 đứt, không đủ để vẽ ranh giới một làn cùng chiều kề bên. Lưu ý trung thực: polygon 9 phủ cả mặt đường rộng (gồm làn bên phải có taxi) chứ không chỉ làn ego → ghi edge case, không tách | Trung bình (không thêm) | Loan; Khánh nếu muốn quy ước cho giao lộ không vạch |
| 5 | clip05_N4 · traffic_light 204, 23 · idx14–20 | `06_…` | `off` = thấy rõ mặt đèn, không đèn nào sáng; `unknown` = không xác định được; đổi màu ≥3 frame là thật | Giữ `off`: mặt đèn thấy rõ, không đèn nào sáng: 204 `off` idx14–19 (6 frame), 23 `off` idx14–20 (7 frame); bộ đếm ngược vẫn sáng; đèn xanh lại ở idx20 (204) và mũi tên xanh ở idx21 (23). Đã kiểm lại crop idx17–22 khi hậu kiểm. **Không khẳng định nguyên nhân** (không có bằng chứng: đèn nháy, nhiễu camera hay chu kỳ đều chưa xác định) | Cao (mặt đèn thấy rõ); nguyên nhân: không biết | Loan |
| 6 | clip06_N6 · drivable 131 · idx16, 17, 19 | `04a_…` (trước), `04b_…` (sau) | Không khoét lỗ quanh xe; không gán vỉa hè, đảo, làn ngược chiều | **Đã lấp (mới trong v4).** Chỉ thêm vùng thỏa cả hai: nằm trong nối-theo-hàng và đã được polygon 131 ở frame lân cận (±2) phủ; vùng phía trên mép đường (đầu người, xe đỗ) không thêm; đảo cỏ nguyên vẹn. Diện tích idx16/17/19: 64k→116k, 77k→116k, 82k→113k (cùng mức các frame lân cận) | Trung bình–cao | Loan xem `04b_…` |
| 7 | clip06_N6 · traffic_sign 124 · idx0–49 | `05_…` | Biển cấm đi ngược chiều = prohibitory; không suy phạm vi áp dụng khi chưa có bằng chứng | Giữ 1 track prohibitory/front. Drivable 131 không đổi. **Không khẳng định** phạm vi: biển quay mặt về xe ta, gắn trên cột ở đầu đảo cỏ | Thấp (phạm vi áp dụng) | Khánh |

## Câu hỏi cụ thể cho anh Khánh (ca 7)
1. Biển cấm đi ngược chiều (track 124) gắn trên cột ở đầu đảo cỏ, mặt biển hướng về camera. Theo hướng xe đi, biển cấm xe từ hướng của ta đi vào nhánh nào — nhánh bên phải đảo hay cả đường đang đi?
2. Nếu biển áp dụng cho nhánh bên phải đảo: giữ drivable 131 (phần mặt đường xanh bên trái đảo) như hiện tại có đúng không?
3. Nếu biển áp dụng cho chính đường ta đang đi: có cần ghi `quy_tac_hien_hanh` mới (drivable vẫn gán vì là mặt đường vật lý, hay loại "vùng cấm")? Guideline hiện chỉ nói "vùng cấm" không gán drivable.
Ảnh đi kèm: `ảnh crop (ngoài repo): 05_clip06_noentry_sign124_idx10.png` và overlay idx0, 10, 25, 49 (có thể xuất thêm nếu Khánh cần).

## Ghi chú về script QC mới (origin/main b286d69)
Script chạy được (xem `QC_SCRIPT_NOTE.md`), có 2 điểm xung đột với cách gán theo guideline:
- QCV-21 [major] "no visible shapes" cho 211/213 vì cả đời track `occluded=1`. Không đổi nhãn để qua QC.
- QCV-22 "image-center ordering" cho lane 80/212 (idx38–47) và 40/41 — heuristic tâm hình; vai trò theo làn ego mới là chuẩn của guideline.
Hai điểm này nên đưa vào danh sách ca quy tắc chưa rõ cho T5b (xem `prep_task5_6/`).

## Các ca đã có bằng chứng, không cần quyết định thêm
209/210 (không tạo outside), drivable 83, đèn 135/161 đã xóa (vật trang trí), clip06 không có lane hợp lệ (chỉ vạch qua đường, mũi tên). Ghi trong `EC_Loan.csv`.
