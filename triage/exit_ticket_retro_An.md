# Exit ticket và Retro — An (G03)

Số liệu lấy từ repo tại origin/main (05/12): `iaa_report.md`, `iaa_v1/IAA_v1_report.md` (f49c7eb), `decision.md` (af93b86), `triage/gold_notes_clip05.md`.

## Exit ticket (3 câu, nộp qua form của coach)

**Câu 1 · F1 của B so với A:** A có 20 box, B có 16 box, 12 cặp khớp IoU ≥ 0,5.
- precision = 12/16 = 0,75; recall = 12/20 = 0,60.
- F1 = 2 · 0,75 · 0,60 / (0,75 + 0,60) = 0,90 / 1,35 = **0,67**.

**Câu 2 · Số flicker:** màu đèn qua 8 frame: đỏ, đỏ, đỏ, xanh, đỏ, xanh, xanh, xanh; đèn thật chỉ đổi đỏ → xanh một lần ở frame 4.
- Có 3 lần đổi (f4 đỏ → xanh, f5 xanh → đỏ, f6 đỏ → xanh); chỉ lần ở f4 là đổi thật.
- Flicker = 3 − 1 = **2**.

**Câu 3 · Mục bắt buộc trong form đề xuất:** **A, B, C, E**.
- A: clip và số frame làm bằng chứng; B: quy tắc hiện hành và vì sao chưa đủ; C: quy tắc đề xuất viết cụ thể; E: ước lượng ảnh hưởng đến nhãn đã gán.
- Không chọn D (tên người làm sai nhiều nhất): form sửa quy tắc, không phân định lỗi người.

## Retro (3 câu)

**1. Chỉ số nào bất ngờ nhất với nhóm và vì sao?**
- Cặp An–Quân ở Round 1 trùng nhau gần như hoàn toàn: F1 tổng **0,894**, đèn khớp **51/51**, biển khớp **184/184** (so bản Quân nộp đầu). Hai bản không độc lập, nên IAA v0 đầu tiên vô nghĩa. Sau khi An làm lại từ pre-label, F1 cặp An v2 – Quân v2 còn **0,307**, và An v2 so An v1 là 0,337.
- Bất ngờ thứ hai: κ facing giảm **1,000 → 0,498** ở cặp Khánh–Quân dù các chỉ số khác tăng (F1 0,297 → 0,740; κ color 0,326 → 0,827).

**2. Quy tắc nào đổi nhiều nhất giữa v0 và v1?**
- **Drivable (CR-G03-01):** từ "1 `direct` làn đang đi + tối đa 1 `alternative` mỗi bên" sang "`direct` = toàn phần đường cùng chiều; `alternative` chỉ khi có vạch làn liền; giao lộ không vạch không có `alternative`". F1 drivable của cặp Khánh–Quân: **0,000 → 1,000**; F1 drivable v0 trung bình 6 cặp là 0,403.
- Kèm theo: bảng ví dụ nhóm biển và ngưỡng màu đèn (CR-G03-03), `dashed` khi thấy ≥ 2 vệt (CR-G03-02).

**3. Nếu có thêm 1 giờ, nhóm sẽ làm gì?**
- **Sửa các lỗi QA đã tìm ra rồi QA lại bằng mẫu mới:** QA kiểm chéo 60 shape (6 clip, Loan 40 + An 20) cho PASS 41, lỗi nặng 2 (3,33 %), lỗi chính 4 (6,67 % > 5 %), chờ CR 6, chưa xác minh 5, nên quyết định hiện là **Rework**. Cần sửa 2 lỗi nặng ở clip03 (T4 f1, T14 f29), biên drivable clip03 T1 và clip07 T11, occluded clip07 T6, group clip07 T8; sau đó lấy mẫu mới để xem lỗi chính xuống dưới 5 % chưa.
- **Làm R2 của An và Loan trên clip05** để IAA v1 đủ 6 cặp (hiện mới 1/6 cặp Khánh–Quân, F1 0,297 → 0,740, chưa kết luận "đạt").
- **Xin coach làm rõ:** cách đọc "vạch làn liền" (6 shape drivable chờ CR-G03-01 chưa tính vào lỗi), định nghĩa QC2-13…20 và bảng severity; Khánh xác nhận 2 lỗi nhẹ của An (QC1-08 hay QC1-07), vì nếu xếp thành lỗi chính thì Major 6/60 = 10,00 %.

## Điều tôi đổi cách làm sau lab

- Lần sau tôi sẽ chạy `iaa_video.py` giữa các bản ngay sau khi gán, không đợi đến lúc nộp. Lần này bản clip05 của tôi và của Quân trùng gần hết (F1 0,894, đèn 51/51, biển 184/184) mà tôi chỉ phát hiện sau khi đã nộp, nên phải làm lại.
- Khi QA chỉ ra một lỗi, tôi sẽ sửa cả track chứ không chỉ shape bị nêu. Lỗi màu đèn T9 và T11 ở clip04 tái xuất hiện ở các frame khác vì tôi chỉ sửa đúng chỗ được chỉ ra.
- Khi quy tắc còn mơ hồ (như T13 và T15 phụ thuộc CR chưa duyệt), tôi sẽ ghi edge case và gửi form trước rồi mới sửa nhãn, không sửa theo phản xạ.
