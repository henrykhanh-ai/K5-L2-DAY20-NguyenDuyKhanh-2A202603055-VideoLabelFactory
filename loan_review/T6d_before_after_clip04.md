# T6d — Bảng trước/sau clip04_N2 (An sửa ở 5c78241), dùng cho slide 5

Đối chiếu theo nhãn + frame + hình dạng, không theo track ID (ID đã đổi từ track 17 trở đi). Xác nhận bằng ảnh `clip04_N2_NNN.png` (frame hiển thị = XML + 1).

| Mẫu | Đối tượng | Lỗi R1 (trước) | Sau sửa | Kết quả sau | Bằng chứng |
|---|---|---|---|---|---|
| S037–S045 (9 shape) | T1 đèn, f13, 18, 22, 39, 44–48 | QC1-08: box gồm bộ đếm ngược | Cạnh trái box dịch vào 8–22 px, box chỉ còn cụm đèn; color=green giữ nguyên, đúng | PASS | Ảnh 013, 018, 022, 039, 044–048: overlay cũ (đỏ) gồm số, mới (xanh) sát cụm đèn |
| S047–S048 (2 shape) | T9 đèn, f48–49 | QC1-08 | Như trên (dịch trái box 27–28 px) | PASS | Ảnh 048, 049 |
| S046 | T12 đèn dọc, f47 | color=unknown dù đèn xanh sáng rõ | Không đổi | Vẫn Major (QC1-08) | Ảnh 047: đèn tròn xanh sáng rõ, shape giống hệt bản cũ |
| S051 | T16 biển cảnh báo + biển phụ, f43 | QC1-10: một box gồm tam giác và tấm phụ | T16 không đổi; An thêm track 27 (warning, f26–49, chỉ tam giác) chồng lên T16; không có track supplementary cho tấm phụ | Vẫn Major (QC1-10) | Ảnh 043 |
| S050 | T13 biển xanh có hình xe buýt, f40 | chưa xác minh (group=mandatory) | Không đổi | Vẫn chưa xác minh | Ảnh 040: biển chữ nhật; v1 ghi hiệu lệnh = tròn, chỉ dẫn = chữ nhật → nghi ngờ, chưa đọc được loại biển |
| S034–S036 | T15 drivable alternative, f5, 6, 12 | chưa xác minh | Không đổi | Vẫn chưa xác minh | Ảnh 005/006/012: giao lộ rộng, không thấy vạch liền; chưa rõ vùng trái cùng chiều hay ngược chiều |
| 43 shape còn lại | clip01 (24) + clip04 (19) | PASS | Không đổi nội dung trong XML (T23 chỉ đổi ID thành 22) | PASS (giữ R1, không xem lại ảnh) | So XML |

| Chỉ số | Trước (R1) | Sau (kiểm lại 05/12) |
|---|---|---|
| PASS | 43 | 54 |
| Major | 13 (21,7%) | 2 (3,33%) |
| Severe | 0 | 0 |
| Chưa xác minh | 4 | 4 |
| Track có Major | 4/18 (22%) | 2/18 (11%) |
| Quyết định | Rework | Hold |

Việc An cần làm: (1) T12 đổi color sang green; (2) T16 tách box tam giác và tấm phụ, gán tấm phụ `supplementary`, và bỏ track trùng (T16 hoặc T27); (3) xác nhận loại biển của T13 và vùng alternative của T15 (hoặc hỏi coach).
