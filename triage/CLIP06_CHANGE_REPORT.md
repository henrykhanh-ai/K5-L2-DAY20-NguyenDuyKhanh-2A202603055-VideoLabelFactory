# Clip06_N6 — thêm biển tên đường nhỏ (theo quyết định của Khánh, CR-G03-03)

Căn cứ: tin nhắn Khánh: guideline v1 chốt biển tên đường là traffic_sign, group=information [CR-G03-03]; thêm track cho tấm nhỏ bên dưới 137. Văn bản guideline v1 / cr_drafts.md chưa có trên origin/main, chưa đối chiếu được; mã CR là do Khánh báo.

## Thay đổi
- CVAT task 21, job 41. Backup trước khi sửa: một file JSON backup local (không đưa lên GitHub) (đủ 4 track cũ). Log: edits_log.jsonl (op create).
- Thêm 1 track (CVAT id 214, XML id 4): label traffic_sign, group=information, facing=front (giống 137; tấm đọc được chữ "ĐƯỜNG ...", chữ dòng 2 không đọc chắc nên chỉ xếp theo quy tắc chung của 137).
- 4 track cũ (124, 126, 131, 137) không đổi: so sánh XML trước/sau cho thấy cả 4 giống hệt (nhãn, thuộc tính, mọi shape), chỉ thêm đúng 1 track. Số track 4 → 5.

## Box (CVAT index; xem ảnh evidence_clip06_streetsign_idx0-6.png, đo từng frame, sai số ±1–2 px)
| idx | x1,y1,x2,y2 |
|---|---|
| 0 | 1071,413,1102,446 |
| 1 | 1033,415,1060,448 |
| 2 | 999,415,1020,445 |
| 3 | 960,416,983,447 |
| 4 | 929,417,944,449 |
| 5 | 895,417,908,448 |
| 6 | 864,417,877,447 |
| 7 | 864,417,877,448 |
| 8 | 869,417,880,449 |
| 9 | outside |

Tất cả keyframe, occluded=0. Tấm nhỏ nằm cùng cột với 137, xoay dần thành cạnh mỏng khi xe tiến lên (rộng 31 → 11 px, cao ≈31 px, đều ≥ 8 px).

## Quyết định cần Khánh xác nhận (không có trong guideline đã đọc)
- Kết thúc track ở idx8, outside từ idx9: từ idx9 đến ≈idx36 chỉ thấy cạnh mỏng (≈8–10 px, mờ, không đọc được chữ) lẫn tán cây; tôi không suy diễn box cho cạnh biển. Nếu Khánh muốn giữ track đến khi cạnh biến mất, cần quy tắc "cạnh mỏng" cụ thể.
- Từ idx0–50, các frame idx37–49: không thấy tấm nhỏ.

## QC (scripts/check_tracks.py v0, 50 frame)
- Trước: 4 track, 0 cờ khác QCV-23, 62 cờ QCV-23 review. Sau: 5 track, 0 cờ khác, 68 cờ QCV-23 (6 cờ mới: track mới idx1–6, do camera tiến nhanh; chỉ review, không là lỗi).
- Chưa chạy QC theo guideline v1 vì chưa có file v1.

## XML
- `team_clip06_N6_Loan_v1guideline.xml` (bản cập nhật; owner/assignee đã bỏ, không có email/localhost). SHA-256 `3fe71b267cfcdf50734c1cd2e4292376da61822c789e664fad0e9016017071e9`.
- Bản Round 1 lịch sử (4 track) giữ nguyên ở origin/main `cvat_export/team_clip06_N6_Loan.xml`; không ghi đè. Bản mới đã đặt tên `team_clip06_N6_Loan_v1guideline.xml` để không lẫn với bản dùng cho IAA/Round 1.
