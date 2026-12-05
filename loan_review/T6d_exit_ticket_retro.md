# T6d — Exit ticket và Retro (Loan, G03)

Số liệu lấy từ repo tại origin/main d308d35 (05/12) và ảnh clip04 ở E:/Day20_data/frames (kiểm lại sau 5c78241 và c4560f3 của An). Ô "Loan điền" là nhận định cá nhân, tôi không điền thay.

## Exit ticket

| Câu hỏi | Trả lời dựa trên số liệu |
|---|---|
| IAA tăng bao nhiêu sau guideline v1? | Chỉ so được 1 cặp độc lập (Khánh–Quân, clip05_N4): F1 0,297 → 0,599 (+0,302); κ color 0,326 → 0,827; κ group 0,125 → 0,428; biển F1 0,339 → 0,776. Không tăng: drivable F1 0 → 0; đèn F1 0,882 → 0,842; κ facing 1,000 → 0,498. |
| Có thể nói v1 "đạt" chưa? | Chưa. v1 mới 1/6 cặp (R2 của An và Loan chưa có); drivable F1 vẫn 0; κ group 0,43 < 0,6; 5 CR còn "chờ coach". |
| QA của tôi ra sao? | Round 1 theo v1 nháp, 60 shape clip01_C01 + clip04_N2, kiểm lại 3 vòng. Vòng 1: PASS 43, Major 13 (21,7%), chưa xác minh 4. Vòng 2 (sau 5c78241): PASS 54, Major 2, chưa xác minh 4. Vòng 3 (sau c4560f3): PASS 56, Major 4 (6,67%), Severe 0, chưa xác minh 0. Không phải QA Round 2. |
| Quyết định? | Rework (Major 6,67% > 5%, Severe 0). T12 và T16 đã sửa đúng; 4 shape trước đây chưa xác minh nay là Major (T13 group, T15 ×3 alternative) theo v1 nháp. Nếu coach bác CR-G03-01 và chấp nhận T15 thì Major 1/60 → Hold. Chưa Release vì còn thiếu QC2-13…20, clip03/07, IAA v1 mới 1/6 cặp, CR chờ coach. |
| Lỗi lặp nhiều nhất | Box đèn gồm bộ đếm ngược (QC1-08): 11 shape (T1 ×9, T9 ×2) trong 13 Major; An đã sửa cả 11, tôi xác nhận bằng ảnh; T12 (color) và T16 (box gồm biển phụ, track trùng) cũng đã sửa ở c4560f3. Đây cũng là ca trong form F3 (T5b) ở clip05. Còn lại: T13 group và T15 alternative. |
| Việc tôi còn nợ | QC2-13…20; kiểm QCD-25…27; xác nhận form CR đã gửi; QA clip03/07 khi có ảnh; chấm lại T13/T15 khi An sửa hoặc coach trả lời CR-G03-01/03. |
| Một điều tôi đổi cách làm sau lab | Loan điền |

## Retro

**Làm được (có bằng chứng):**
- T3c: clip02_C07 lane 212 bắt đầu idx35 theo ngưỡng 20 px; lane 80 sau RDP 3795 → 317 điểm, lệch tối đa 1,47 px so với bản cũ; xem 50/50 frame clip02 và clip06 (T3c_REPORT.md).
- T5: triage 10 ca clip05_N4 (T5a-01…10), 5 form CR (F1–F5), trong đó cả 5 sau đó được Khánh cấp mã CR-G03-01…05. Gold của An áp dụng đúng hướng F1 (drivable 1 `direct`, bỏ `alternative`).
- T6d: 60 shape QA có tiêu chí và mã lỗi (qc2_sheet.csv); báo 4 shape chưa xác minh thay vì đoán; kiểm lại bằng ảnh sau khi An sửa, giữ kết quả R1 ở cột r1_* để truy vết (bảng trước/sau: T6d_before_after_clip04.md).

**Chưa tốt / rủi ro:**
- QA dùng export Round 1 vì Round 2 chưa xong, nên kết quả QA không phản ánh bản cuối. Hai lượt kiểm lại chỉ phủ 17 shape từng bị Major/chưa xác minh; 43 shape PASS được giữ theo R1 vì XML không đổi qua 5c78241 và c4560f3, tôi chưa xem lại ảnh.
- Thiếu ảnh clip03/07 → QA chỉ phủ 2 clip trong 5 clip có export.
- Không đọc được Google Sheet (cần cấp quyền connector) nên không xác minh được trạng thái gửi form.
- Quyết định QA phụ thuộc CR-G03-01/03 chưa được coach duyệt (T13, T15). gold_notes_clip05.md đã được An cập nhật khớp số tính lại (19 track; 0,599; 0,835; 0,681).

**Việc nhóm nên làm tiếp:**
1. R2 của An và Loan trên clip05 → tính đủ 6 cặp IAA v1.
2. Chốt cách đọc "vạch làn liền" (drivable F1 = 0 giữa Khánh và Quân; gold_notes mục "Rủi ro" đã nêu, nên ghi thành ca B hỏi coach).
3. Tìm nguyên nhân κ facing 0,498 và κ group 0,428.
4. Chờ coach duyệt CR-G03-01…05 rồi tính lại IAA/QA nếu có CR bị Reject.

**Loan điền:** điều bất ngờ nhất; điều muốn làm khác; cần hỗ trợ gì.
