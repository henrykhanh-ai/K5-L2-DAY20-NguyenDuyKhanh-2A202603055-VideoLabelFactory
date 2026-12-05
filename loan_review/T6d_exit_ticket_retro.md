# T6d — Exit ticket và Retro (Loan, G03) — cập nhật sau QA toàn lô 05/12

> **Cập nhật 05/12 (DRAFT):** leader chốt phương án QA kiểm chéo 60 shape (Loan 40, An 20, seed 20, không có clip05) thay cho phương án 63 shape. Nội dung bên dưới là kết quả của phương án 63 shape (giữ nguyên làm lịch sử, bản sao ở `loan_review/history/T6d_exit_ticket_retro_lot63_0d0a227.md`); **không** dùng làm kết luận cho mẫu kiểm chéo. Kết quả kiểm chéo hiện có: `loan_review/T6d_cross/T6d_cross_report.md`. Kết quả chung 60 shape (đã có CSV của An): PASS 41, Minor 2, Major độc lập 4 (6,67%), Severe 2, chờ CR 6, chưa xác minh 5 → đề xuất Rework; chi tiết ở `T6d_cross_report.md` mục 10 và `decision.md`. Leader xác nhận không chờ định nghĩa QC2-13…20 (QC2 chưa được đánh giá). Các ô cá nhân ở bảng dưới vẫn do Loan điền.


Số liệu từ origin/main 2847a7c, báo cáo `loan_review/T6d_lot/T6d_lot_QA_report.md`. Ô "Loan điền" là nhận định cá nhân, tôi không điền thay. Bản trước (QA vòng 4 clip01/04, Hold) lưu ở `loan_review/history/T6d_exit_ticket_retro_vong4.md`.

## Exit ticket

| Câu hỏi | Trả lời dựa trên số liệu |
|---|---|
| IAA tăng bao nhiêu sau guideline v1? | Chỉ so được 1 cặp độc lập (Khánh–Quân, clip05_N4, f49c7eb): F1 0,297 → 0,740 (+0,443); drivable 0,000 → 1,000; biển 0,339 → 0,776; lane 0,153 → 0,220; κ color 0,326 → 0,827; κ group 0,125 → 0,428. Không tăng: đèn F1 0,882 → 0,842; κ facing 1,000 → 0,498. |
| Có thể nói v1 "đạt" chưa? | Chưa. v1 mới 1/6 cặp; lane F1 0,22; κ group 0,43 < 0,6; κ facing 0,50; 6 CR chưa có kết quả coach; Form mới có 2 form (CR-04, CR-06 theo Khánh). |
| QA của tôi ra sao? (lô 63 shape, lịch sử) | QA toàn lô 7 clip, 63 shape (9/clip, seed 20, phân tầng): PASS 50, Minor 0, Major độc lập 5 (7,94%), Major chờ CR 4 (clip01, phụ thuộc CR-G03-01), Severe 1, chưa xác minh 3. Không dùng 3/60 của clip01/04 để đại diện lô. clip03 và clip07 xem bằng ảnh trích từ mp4, chưa đối chiếu ảnh Drive của Khánh. |
| Quyết định? | **Rework**: có 1 lỗi nặng (QC1-08, clip03 T4 f1: đèn tối nhưng gán green) và lỗi chính 7,94% > 5% ngay cả khi coach từ chối CR-G03-01. Vòng 4 clip01/04 trước đó là Hold; kết quả đó chỉ cho 2 clip. |
| Lỗi lặp nhiều nhất | Biên drivable khoét quanh xe khác (3 shape ở clip03, clip06, clip07, quy tắc có từ v0); clip01 chưa rà theo v1 (direct/alternative). Bài học: kiểm nhãn bằng số đo khi vạch mảnh (tôi đã nhận định sai bằng mắt ở S012/S013 và sửa sau khi đo). |
| Việc tôi còn nợ | Xin định nghĩa QC2-13…20; so ảnh Drive của Khánh với ảnh trích clip03/07; xem 3 shape chưa xác minh (clip03 T22, clip05 T13, clip07 T12); quét false negative từng frame; kiểm 9 ảnh triage/evidence đã trong repo (QCD-26); xác nhận người gửi CR-04/CR-06; chờ coach. |
| Một điều tôi đổi cách làm sau lab | Loan điền |

## Retro

**Lô (05/12):** chọn mẫu trước, cố định seed 20 và SHA-256 trước khi xem nhãn; xem 63 ảnh có overlay; lỗi đo bằng số khi cần; lịch sử 4 vòng clip01/04 để riêng.

**Làm được (có bằng chứng):** mẫu phân tầng 9/clip, 63 shape, manifest MD5/SHA-256 từng XML, đối chiếu phương pháp trích frame khớp từng pixel 250/250 frame, kiểm QCD-27 trên 350 frame (0 trùng, 1280 px).

**Chưa tốt / rủi ro:** thiếu QC2-13…20; 3 shape chưa xác minh; chưa quét false negative; clip03/07 chưa có ảnh Drive; clip05 chọn gold, cần Khánh xác nhận; một số mã dựa vào tên QC1 rút gọn (chưa có file định nghĩa gốc).

**Việc nhóm nên làm tiếp:** (1) R2 của An và Loan trên clip05 để đủ 6 cặp IAA v1; (2) hỏi coach CR-G03-01 (quyết định clip01 và drivable); (3) sửa T4 clip03, biên drivable clip03/06/07, biển T10 clip03, occluded T8 clip07; (4) QA lại bằng mẫu mới sau khi sửa.

**Loan điền:** điều bất ngờ nhất; điều muốn làm khác; cần hỗ trợ gì.
