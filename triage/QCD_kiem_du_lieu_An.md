# Kiểm dữ liệu QCD-25…27 (An, Reviewer R2) — theo đề mới của coach

Đề mới (`Lab_Day_20.html`, sửa 05/12 12:46), Task 6 và mục 7: kiểm thêm QCD-25…27 trên toàn bộ `sources.csv` và `frames/`; ghi mã QCD vào `qc2_sheet.csv` và memo. **Khánh đang ghi "QCD không thuộc đề nhóm mình"; đề mới của coach có QCD, nên cần Khánh xác nhận lại.**

Kiểm bằng `ffprobe`, `ffmpeg -f framemd5` trên `day20-team-kit/clips/main7/*.mp4` (7 clip) và đọc `sources.csv`.

| Mã | Mức | Kiểm tra | Kết quả |
|---|---|---|---|
| QCD-25 Nguồn | nặng | Mỗi clip có dòng `sources.csv` với nguồn hợp lệ và giấy phép | **Đạt**: 7/7 dòng có `source_type`, `url_or_owner`, `licence_or_consent` (CC BY 3.0, yt-dlp 04/12), `start_time`, `scene`. Không có cột nguồn trống |
| QCD-26 Quyền riêng tư | chính | Ảnh đưa ra ngoài thư mục nhóm đã làm mờ biển số, mặt người, không lộ GPS | **Đạt trên các ảnh đã xem**: slide dùng ảnh làm mờ; 8 ảnh trong `triage/evidence/` đã xem 3 ảnh (c2, c5, c6): không thấy biển số hay mặt người rõ. Chưa xem hết 8 ảnh |
| QCD-27 Quy cách | nhẹ | Đúng 20 frame / clip, rộng 1280 px, tên và thứ tự đúng, không frame trùng | **Đạt, có ghi chú**: 7/7 clip có 50 frame (10 s) thay vì 20; coach đã đồng ý cho làm nhiều frame hơn quy định nên không tính lỗi. Rộng 1280 px: 7/7 đạt. Frame trùng: 0/7 clip. Tên file và thứ tự chưa kiểm (frame cắt từ mp4) |

Điểm lệch khác so với đề mới (ảnh hưởng barem "Thu thập dữ liệu" 10 điểm, không phải mã QCD):
- **Số clip:** 7 clip thay vì 10 (số frame mỗi clip lớn hơn quy định đã được coach đồng ý, nên không tính). Đề: "dưới 8 clip hợp lệ nhận gói dữ liệu dự phòng, tối đa 3/10 điểm thu thập" (mục 5, mục 8).
- **Video gốc:** 5 video khác nhau (clip04 và clip06 cùng video `N_Oh9jXqXs4`; clip05 và clip07 cùng video `-dmbiBVPVZg`), đề yêu cầu 10 video khác nhau, mỗi video một đoạn.
- **Overlap clip:** 1 (clip05_N4), đề yêu cầu 2 (ít nhất 1 giao lộ có đèn và 1 đoạn vạch mờ hoặc xe máy che nhiều).
- **`recorded_date`** trống ở 7/7 dòng (đề: "nếu biết").
- **Chưa có** `contact_sheet.jpg`, thư mục `code/` (nhóm dùng `scripts/`), và `frames/` (đang bị `.gitignore`, lưu ở Drive).

Tác động lên quy tắc quyết định: QCD-25 đạt nên không ép Hold; QCD-26 và QCD-27 không có lỗi trong phạm vi đã kiểm. Memo 5 dòng của đề mới có thêm: "Dữ liệu: … clip / … frame (… tự quay, … Creative Commons)" và "lỗi dữ liệu (QCD): …". Với nhóm: 7 clip / 350 frame (0 tự quay, 7 Creative Commons); lỗi dữ liệu QCD: 0 nặng, 0 chính, 0 nhẹ (trong phạm vi đã kiểm).
