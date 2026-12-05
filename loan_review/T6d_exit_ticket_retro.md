# T6d — Exit ticket và Retro (Loan, G03)

Số liệu lấy từ repo tại origin/main d308d35 (05/12) và ảnh clip04 ở E:/Day20_data/frames (kiểm lại sau 5c78241 và c4560f3 của An). Ô "Loan điền" là nhận định cá nhân, tôi không điền thay.

## Exit ticket

| Câu hỏi | Trả lời dựa trên số liệu |
|---|---|
| IAA tăng bao nhiêu sau guideline v1? | Chỉ so được 1 cặp độc lập (Khánh–Quân, clip05_N4): F1 0,297 → 0,740 (+0,443); drivable 0,000 → 1,000; biển 0,339 → 0,776; lane 0,153 → 0,220; κ color 0,326 → 0,827; κ group 0,125 → 0,428. Không tăng: đèn F1 0,882 → 0,842; κ facing 1,000 → 0,498. (Số của báo cáo chính thức f49c7eb; R2 Quân MD5 1927f215…, 18 track.) |
| Có thể nói v1 "đạt" chưa? | Chưa. v1 mới 1/6 cặp (R2 của An và Loan chưa có); lane F1 0,22; κ group 0,43 < 0,6; κ facing 0,50; 5 CR còn "chờ coach". |
| QA của tôi ra sao? | Theo v1 nháp, chỉ clip01_C01 + clip04_N2, không phải QA Round 2. V1–V3 dùng cùng mẫu 60 shape: V1 PASS 43 / Major 13 / chưa xác minh 4; V2 54 / 2 / 4; V3 56 / 4 / 0. V4 (sau 84d7a5c của An) lấy mẫu mới 60 shape (seed 20 trên export mới), xem trực quan đủ 60: PASS 57, Minor 0, Major 3 (5,00%), Severe 0, chưa xác minh 0. Hai mẫu khác nhau nên không kết luận lỗi giảm từ 13 xuống 3. |
| Quyết định? | Hold. Major 3/60 = 5,00% không vượt 5%, Severe 0 nên không Rework; chưa Release vì CR-G03-01…05 chờ coach, IAA v1 mới 1/6 cặp, thiếu QC2-13…20 và QA clip03/07, và còn 9 shape T9/T11 cùng lỗi ngoài mẫu (thêm 1 Major là thành Rework). |
| Lỗi lặp nhiều nhất | V1: box đèn gồm bộ đếm ngược (11/13 Major), An đã sửa. V4: color=unknown dù bóng xanh sáng rõ (T9, T11; T12 đã sửa nhưng lỗi tái xuất hiện ở track khác). Bài học: sửa theo track chứ không theo shape mẫu. |
| Việc tôi còn nợ | QC2-13…20; kiểm QCD-25…27; xác nhận form CR đã gửi; QA clip03/07 khi có ảnh; chấm lại T9/T11 khi An sửa; chờ coach trả lời CR-G03-01…05. |
| Một điều tôi đổi cách làm sau lab | Loan điền |

## Retro

**Vòng 4 (84d7a5c):** An sửa T13/T7/T2 information, xoá T15 alternative, đèn f0–2 red, tách cụm 3 biển (T26/T27/T28), thêm biển phụ T25: tất cả đúng khi so ảnh gốc. Mẫu mới 60 shape: Major 3 do color=unknown (T9 ×2, T11 ×1). Ngoài mẫu: T9 ×3 và T11 ×6 frame cùng lỗi; T1 f4 và T7 f46 cần An xem lại. IAA v1 chính thức (`iaa_v1/IAA_v1_report.md`, f49c7eb): F1 0,740, drivable 1,000. CR vẫn "chờ coach".

**Làm được (có bằng chứng):**
- T3c: clip02_C07 lane 212 bắt đầu idx35 theo ngưỡng 20 px; lane 80 sau RDP 3795 → 317 điểm, lệch tối đa 1,47 px so với bản cũ; xem 50/50 frame clip02 và clip06 (T3c_REPORT.md).
- T5: triage 10 ca clip05_N4 (T5a-01…10), 5 form CR (F1–F5), trong đó cả 5 sau đó được Khánh cấp mã CR-G03-01…05. Gold của An áp dụng đúng hướng F1 (drivable 1 `direct`, bỏ `alternative`).
- T6d: 60 shape QA có tiêu chí và mã lỗi (qc2_sheet.csv); báo 4 shape chưa xác minh thay vì đoán; kiểm lại bằng ảnh sau khi An sửa, giữ kết quả R1 ở cột r1_* để truy vết (bảng 4 vòng: T6d_before_after_clip04.md; mẫu cũ: qc2_sheet_mau1_vong1-4.csv).

**Chưa tốt / rủi ro:**
- QA không phải Round 2 và chỉ phủ 2 clip (clip01, clip04). Vòng 4 dùng mẫu mới nên không so trực tiếp với vòng 1–3. Ở R1–R3 tôi chấm PASS cho T2 (mandatory trên biển chữ nhật xanh), là nhận định lỏng; An đã sửa sang information.
- Thiếu ảnh clip03/07 → QA chỉ phủ 2 clip trong 5 clip có export.
- Không đọc được Google Sheet (cần cấp quyền connector) nên không xác minh được trạng thái gửi form.
- Quyết định QA phụ thuộc CR-G03-01/03 chưa được coach duyệt. gold_notes_clip05.md của An còn số cũ (0,599; Quân–gold 0,681); số hiện hành: Khánh–Quân 0,740, Khánh–gold 0,835, Quân–gold 0,810.

**Việc nhóm nên làm tiếp:**
1. R2 của An và Loan trên clip05 → tính đủ 6 cặp IAA v1.
2. Hỏi coach cách đọc "vạch làn liền" (CR-G03-01): drivable Khánh–Quân đã khớp 1,000 sau khi Quân vẽ lại direct, nhưng kết quả phụ thuộc cách đọc này.
3. Tìm nguyên nhân κ facing 0,498 và κ group 0,428.
4. Chờ coach duyệt CR-G03-01…05 rồi tính lại IAA/QA nếu có CR bị Reject.

**Loan điền:** điều bất ngờ nhất; điều muốn làm khác; cần hỗ trợ gì.
