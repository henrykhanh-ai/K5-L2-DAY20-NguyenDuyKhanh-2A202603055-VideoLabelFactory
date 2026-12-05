# Hướng dẫn cho An: QA độc lập 20 shape của Loan (clip02_C07, clip06_N6)

Gửi kèm: `an_handover_20shapes.csv` (SHA-256 `da9e1bd3…7a8c`). Loan chưa điền hộ bất kỳ ô kết quả nào.

1. **Xác nhận trước khi bắt đầu:** seed 20, 10 shape/clip, danh sách mẫu và XML (commit trong cột `xml_commit`, hash trong `xml_sha256`). Nếu bạn không đồng ý, báo trước; **không đổi danh sách sau khi biết kết quả QA**.
2. **Ảnh:** clip02/clip06 là ảnh nhóm (Loan gửi qua kênh nội bộ). Ảnh có thể có biển số, mặt người: **không đưa lên GitHub, không đưa vào slide khi chưa làm mờ**. Nếu cần ảnh minh hoạ cho slide, phải làm mờ trước.
3. **Với mỗi shape:** mở ảnh gốc và overlay, đối chiếu class, hình học, thuộc tính; xem frame lân cận nếu đánh giá lỗi video (nhảy hình, flicker, vòng đời track, occluded). Lane nên đo lệch bằng số khi vạch mảnh (≤ 5 px, QC1-04).
4. **Điền các cột:** `ket_qua` (PASS / MAJOR / SEVERE / MINOR / CHO_CR_DUYET / CHUA_XAC_MINH), `error_code`, `severity` (nặng / chính / nhẹ), `phu_thuoc_CR`, `rule_guideline`, `loai_loi` (shape hoặc track), `evidence_note` (bằng chứng cụ thể), `anh_nguon`, `checked_by`.
5. **Mã lỗi:** chỉ QC1-01…12, QC2-13…20, QCV-21…24, severity theo phiếu chính thức (xem bảng trong `T6d_cross_report.md`). Không dùng QCD. **Không tự đặt mã hoặc mức.** Riêng QC2-13…20: chưa có định nghĩa chi tiết trong tài liệu nhóm đang có; nếu bạn có phiếu QC2 đầy đủ, dùng nó và ghi nguồn.
6. **Quy tắc có hiệu lực và CR:** guideline v0 là quy tắc có hiệu lực. CR-G03-01…06 chưa được coach duyệt; lỗi chỉ xảy ra nếu một CR chưa duyệt được áp dụng thì ghi `CHO_CR_DUYET` và tên CR, không tính là Major.
7. **Một shape chỉ có một kết quả/severity.** Lỗi cấp track (ví dụ occluded sai ở frame ngoài mẫu) ghi ở `loai_loi=track` và `evidence_note`, không nhân đôi shape.
8. **Không tự QA clip của bạn;** không sửa annotation của ai. Trả lại file CSV đã điền (đừng sửa các cột nhận diện mẫu).
