# T6d — Bảng trước/sau clip04_N2 qua 3 vòng QA (dùng cho slide 5)

Đối chiếu theo nhãn + frame + hình dạng, không theo track ID (ID đã đổi). Xác nhận bằng ảnh `E:\Day20_data\frames\clip04_N2\clip04_N2_NNN.png` (frame hiển thị = XML + 1). Vòng 1 = export 3e550c4 (04/12); vòng 2 = sau 5c78241; vòng 3 = sau c4560f3 (An, 05/12 11:29).

## Từng shape

| Mẫu | Đối tượng | Vòng 1 | Vòng 2 (5c78241) | Vòng 3 (c4560f3) | Bằng chứng vòng 3 |
|---|---|---|---|---|---|
| S037–S045 (9) | T1 đèn, f13, 18, 22, 39, 44–48 | Major QC1-08 (box gồm bộ đếm ngược) | PASS (box chỉ còn cụm đèn) | PASS (không đổi) | Ảnh 013…048 |
| S047–S048 (2) | T9 đèn, f48–49 | Major QC1-08 | PASS | PASS (không đổi) | Ảnh 048, 049 |
| S046 | T12 đèn dọc, f47 | Major QC1-08 (color=unknown) | Major (không đổi) | **PASS** | color=green ở 4/4 shape; ảnh 047 thấy đèn tròn xanh sáng |
| S051 | Biển tam giác cảnh báo, f43 | Major QC1-10 (một box gồm tam giác + tấm phụ) | Major (T16 không đổi, thêm T27 chồng) | **PASS** | Box (805,310)–(816,320) chỉ bao tam giác, warning/front; track trùng đã xoá. Ghi nhận: tấm phụ chưa có box riêng (≈ 11×8–9 px, sát ngưỡng 8 px) |
| S050 | T13 biển xanh xe buýt, f40 | Chưa xác minh | Chưa xác minh | **Major** | Ảnh 040 phóng 16×: biển chữ nhật xanh có xe buýt + mũi tên; v1: chữ nhật xanh = information, đang gán mandatory |
| S034–S036 | T15 drivable alternative, f5, 6, 12 | Chưa xác minh | Chưa xác minh | **Major (3)** | Ảnh 005/006/012: giao lộ rộng, không có vạch làn liền; CR-G03-01 (nháp): alternative chỉ khi có vạch liền |
| 43 shape còn lại | clip01 (24) + clip04 (19) | PASS | PASS | PASS | XML không đổi qua cả hai commit (T23 chỉ đổi ID); không xem lại ảnh |

## Tổng hợp

| Chỉ số | Vòng 1 | Vòng 2 | Vòng 3 |
|---|---|---|---|
| PASS | 43 | 54 | 56 |
| Major | 13 (21,7%) | 2 (3,33%) | 4 (6,67%) |
| Minor / Severe | 0 / 0 | 0 / 0 | 0 / 0 |
| Chưa xác minh | 4 | 4 | 0 |
| Track có Major | 4/18 | 2/18 | 2/18 |
| Quyết định | Rework | Hold | **Rework** |

Vòng 3: số Major tăng không phải do An làm hỏng thêm; 4 shape trước đây chưa xác minh nay có bằng chứng ảnh và quy tắc v1 nháp cho thấy là lỗi. Hai lỗi T12, T16 đã hết.

## Việc An cần làm

1. T13: đổi group sang `information` (nếu đúng là biển chỉ dẫn làn xe buýt); kiểm tra T7 (biển giống cạnh bên, cũng đang `mandatory`).
2. T15: bỏ track drivable `alternative` ở giao lộ không vạch (như gold clip05), hoặc nêu căn cứ có vạch liền.
3. Biển phụ dưới tam giác (f35–49): quyết định có tạo track `supplementary` không (cao ≈ 8–9 px, sát ngưỡng 8 px).
