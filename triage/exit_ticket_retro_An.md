# Exit ticket và Retro — An (G03)

Bản này theo đề mới của coach (`Lab_Day_20.html`, sửa 05/12 12:46). Số liệu lấy từ repo tại origin/main (05/12): `iaa_report.md`, `iaa_v1/IAA_v1_report.md` (f49c7eb), `decision.md`, `triage/gold_notes_clip05.md`. Phần "Điều tôi đổi cách làm" là nhận định cá nhân, An cần đọc lại và sửa theo ý mình trước khi nộp.

## Exit ticket (3 câu, nộp qua form của coach)

**Câu 1 · F1 của B so với A:** A có 20 box, B có 16 box, 12 cặp khớp IoU ≥ 0,5.
- precision = 12/16 = 0,75; recall = 12/20 = 0,60.
- F1 = 2 · 0,75 · 0,60 / (0,75 + 0,60) = 0,90 / 1,35 = **0,67**.

**Câu 2 · Số flicker:** màu đèn qua 8 frame: đỏ, đỏ, đỏ, xanh, đỏ, xanh, xanh, xanh; đèn thật chỉ đổi đỏ → xanh một lần ở frame 4.
- Có 3 lần đổi (f4 đỏ → xanh, f5 xanh → đỏ, f6 đỏ → xanh); chỉ lần ở f4 là đổi thật.
- Flicker = 3 − 1 = **2**.

**Câu 3 · Chọn nguồn video hợp lệ** (đề mới của coach, mục 3 và 10: "chọn nguồn video hợp lệ"). Hợp lệ khi:
- Tự quay (người quay không phải người lái, điện thoại hoặc camera kẹp giá cố định) hoặc camera hành trình của người thân có đồng ý dùng nội bộ.
- Video trên mạng có giấy phép Creative Commons ghi rõ trên trang video (CC BY hoặc tương đương), chỉ dùng trong lớp.
- Không hợp lệ: video YouTube giấy phép chuẩn, video đăng lại trên TikTok hoặc Facebook không rõ chủ, clip tai nạn hoặc "camera giao thông hài", dataset có điều khoản riêng chưa đọc (WoodScape, BDD100K), clip quay khi người quay đang lái, video tua nhanh hoặc quay dọc.
- (Câu ở bản đề cũ về mục bắt buộc của form CR: chọn A, B, C, E; không chọn tên người làm sai.)

## Retro (3 câu)

**1. Chỉ số nào bất ngờ nhất với nhóm và vì sao?**
- Cặp An–Quân ở Round 1 trùng nhau gần như hoàn toàn: F1 tổng **0,894**, đèn khớp **51/51**, biển khớp **184/184** (so bản Quân nộp đầu). Hai bản không độc lập, nên IAA v0 đầu tiên vô nghĩa. Sau khi An làm lại từ pre-label, F1 cặp An v2 – Quân v2 còn **0,307**, và An v2 so An v1 là 0,337.
- Bất ngờ thứ hai: κ facing giảm **1,000 → 0,498** ở cặp Khánh–Quân dù các chỉ số khác tăng (F1 0,297 → 0,740; κ color 0,326 → 0,827).

**2. Quy tắc nào đổi nhiều nhất giữa v0 và v1?**
- **Drivable (CR-G03-01):** từ "1 `direct` làn đang đi + tối đa 1 `alternative` mỗi bên" sang "`direct` = toàn phần đường cùng chiều; `alternative` chỉ khi có vạch làn liền; giao lộ không vạch không có `alternative`". F1 drivable của cặp Khánh–Quân: **0,000 → 1,000**; F1 drivable v0 trung bình 6 cặp là 0,403.
- Kèm theo: bảng ví dụ nhóm biển và ngưỡng màu đèn (CR-G03-03), `dashed` khi thấy ≥ 2 vệt (CR-G03-02).

**3. Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip)?**
- **Nguồn:** `sources.csv` có 7 clip nhưng chỉ **5 video gốc khác nhau** (clip04 và clip06 cùng một video, clip05 và clip07 cùng một video); đề yêu cầu 10 video khác nhau, mỗi video một đoạn. Sẽ thu thập đủ 10 video khác nhau (ưu tiên tự quay hoặc camera hành trình có đồng ý) và điền `recorded_date` (hiện trống ở 7/7 dòng).
- **Quy cách:** nhóm dùng 50 frame (10 s) mỗi clip thay vì 20; coach đã đồng ý cho làm nhiều frame hơn quy định, nên giữ nguyên.
- **Overlap clip:** đề yêu cầu 2 overlap clip (ít nhất 1 giao lộ có đèn và 1 đoạn vạch mờ hoặc xe máy che nhiều); nhóm chỉ có 1 (clip05_N4). Sẽ chọn 2 clip khó, tránh để hai người cùng giữ pre-label (cặp An–Quân từng trùng F1 0,894).
- Thêm vào mẫu thử sớm: chạy `iaa_video.py` giữa các bản ngay sau khi gán.

## Điều tôi đổi cách làm sau lab (An điền)

Gợi ý theo diễn biến thật, An sửa lại cho đúng ý:
- Chạy `iaa_video.py` giữa các bản **ngay sau khi gán**, trước khi nộp, để phát hiện bản trùng sớm (lần này phát hiện sau khi đã nộp).
- Sửa theo **track** (cả đoạn), không chỉ theo shape được QA chỉ ra (lỗi màu đèn T9/T11 tái xuất hiện ở frame khác).
- Không sửa theo phản xạ khi quy tắc còn mơ hồ (T13/T15 phụ thuộc CR chưa duyệt); ghi edge case rồi mới sửa.
