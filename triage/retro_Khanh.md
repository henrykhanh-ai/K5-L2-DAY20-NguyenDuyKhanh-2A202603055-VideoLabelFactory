# Retro — Khánh (G03, Guideline owner R1 · Annotator R2)

Số liệu lấy từ repo (main, 05/12): `prelabel_report.md`, `iaa_report.md` (mục 1–8), `iaa_v1/IAA_v1_report.md` (f49c7eb), `changelog.md`, `decision.md`.
Exit ticket: lớp không phát form coach nên không làm.

## 1. Chỉ số nào bất ngờ nhất với nhóm và vì sao?
- **Tỉ lệ pre-label bị xoá: 86,2 %** (662/768 track; chỉ 1,6 % giữ nguyên, 12,2 % sửa). Tôi chọn Mask2Former + SAM 2.1 vì nghĩ model lớn sẽ đỡ việc, nhưng trên đường Việt Nam phần lớn track là mảnh vụn drivable và biển nhỏ phải xoá. Pre-label giúp ít hơn tôi tưởng, và còn kéo đồng thuận lên giả.
- Ví dụ đồng thuận giả: **drivable An–Loan F1 1,000 ở v0** không phải vì hai bạn thống nhất quy tắc mà vì cả hai giữ nguyên đúng track drivable của pre-label (trùng pre-label 0,98 và 1,00). Nếu chỉ nhìn F1 thì tưởng quy tắc drivable đã rõ, trong khi trung bình 6 cặp chỉ 0,403.

## 2. Quy tắc nào của guideline đổi nhiều nhất giữa v0 và v1?
- **Drivable (CR-G03-01).** v0 ghi "1 `direct` (làn đang đi) + tối đa 1 `alternative` mỗi bên", và 4 người đọc "làn đang đi" theo 4 cách. v1 định nghĩa lại: `direct` = toàn bộ phần đường cùng chiều tới dải phân cách/vạch tim; `alternative` chỉ khi có vạch làn liền; giao lộ không vạch không có `alternative`; dải phân cách luôn nằm ngoài polygon.
- Kết quả trên cặp Quân–Khánh: drivable F1 **0,000 → 1,000**, F1 tổng **0,297 → 0,740**. Nhưng mức tăng này có được sau khi cả hai bản R2 sửa lại theo CR-G03-01 khi đối chiếu ảnh (bản R2 đầu của tôi còn một `alternative` nằm bên kia dải phân cách), nên tôi ghi rõ ba mốc 0,532 → 0,599 → 0,740 trong `iaa_report.md`.
- Còn chưa ổn sau v1: lane F1 0,220 và κ group biển 0,428 (< 0,6), là việc của guideline v2.

## 3. Nếu có thêm 1 giờ, nhóm sẽ làm gì?
- Sửa các lỗi QA kiểm chéo đã chỉ ra (2 lỗi nặng ở clip03, biên drivable clip03/clip07, occluded và group clip07) rồi QA lại bằng mẫu mới, vì quyết định hiện là **Rework** (lỗi nặng 2/60, lỗi chính 4/60 = 6,67 %).
- Viết thêm quy tắc lane cho v2 (độ dài vạch cần vẽ, vạch xa), vì lane vẫn là lớp đồng thuận thấp nhất ở cả v0 (0,30) và v1 (0,22).
- Làm thêm R2 cho bản An và bản Loan trên clip05 để IAA v1 có nhiều hơn 1 cặp.

## Điều tôi đổi cách làm sau lab
- Với vai Guideline owner: viết quy tắc kèm ảnh ví dụ ngay từ v0 cho các chỗ dễ đọc nhiều cách (drivable, nhóm biển), thay vì chỉ một câu định nghĩa.
- Làm đúng thứ tự quy trình kể cả khi trễ hạn: lần này QA bị làm trước Round 2 rồi phải làm lại nhiều vòng; bảng phân việc ban đầu cũng có chỗ sai (vd. "clip riêng chia đều" ở Round 2) gây sửa tới lui.
- Tự kiểm nhãn của mình bằng ảnh trước khi tính IAA, không chỉ dựa vào `check_tracks.py` báo 0 lỗi nặng.
