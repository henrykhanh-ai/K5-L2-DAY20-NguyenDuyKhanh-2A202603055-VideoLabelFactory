# Báo cáo đồng thuận (IAA) — overlap clip05_N4

> **IAA v0 — 4 annotator độc lập, 6 cặp** (cập nhật 04/12 21:35). Công cụ: `scripts/iaa_video.py` (box/polygon khớp IoU ≥ 0,5 bằng Hungarian; polyline khớp khi lệch ≤ 5 px). Kết quả từng cặp: `iaa_v0/<A>_<B>.md|json|txt`.
> **Lịch sử bản nộp:** bản clip05 đầu tiên của An (`_cu/team_clip05_N4_An_v1.xml`) và bản export đầu tiên của Quân (`_cu/team_clip05_N4_Quan (1).zip`, cùng nội dung `_cu/team_clip05_N4_Quan_v2_fixed.xml`) trùng nhau gần tuyệt đối (drivable F1 0,990; đèn 51/51; biển 184/184) nên không độc lập. (File `_cu/team_clip05_N4_Quan_v1.xml` là bản khác: so với An v1 drivable F1 0,048, đèn 51/51, biển 184/184; kiểm lại 05/12.) Nhóm quyết định An làm lại từ pre-label (`team_clip05_N4_An.xml` = v2), Quân sửa lỗi bản của mình (v2). Bản cũ lưu ở `cvat_export/_cu/`. Bản An v2 so với An v1: F1 0,337; so với Quân v2: F1 0,307 → độc lập.

## 1. F1 theo cặp và theo lớp

| Cặp | F1 tổng | drivable | lane | traffic_light | traffic_sign | lệch polyline (px) |
|---|---|---|---|---|---|---|
| An – Loan | 0,704 | 1,000 | 0,644 | 0,380 | 0,750 | 2,37 |
| Khánh – Loan | 0,577 | 0,709 | 0,238 | 0,752 | 0,611 | 3,41 |
| An – Khánh | 0,447 | 0,709 | 0,243 | 0,263 | 0,465 | 2,77 |
| Quân – Loan | 0,434 | 0,000 | 0,367 | 0,697 | 0,556 | 0,00 |
| An – Quân | 0,307 | 0,000 | 0,144 | 0,193 | 0,503 | 2,18 |
| Quân – Khánh | 0,297 | 0,000 | 0,153 | 0,882 | 0,339 | 3,35 |
| **TB 6 cặp** | **0,461** | **0,403** | **0,298** | **0,528** | **0,537** | 2,35 |

Lệch polyline chỉ tính trên các cặp lane đã khớp; cả 6 cặp ≤ 5 px (ngưỡng Day 11).

## 2. Cohen's kappa thuộc tính (trên các cặp nhãn đã khớp)

| Cặp | color (đèn) | group (biển) | position (lane) | style (lane) |
|---|---|---|---|---|
| An – Loan | 0,976 | 0,955 | 1,000 | 1,000 |
| Khánh – Loan | 0,307 | −0,093 | 1,000 | 0,000 |
| An – Khánh | 0,610 | −0,002 | 1,000 | 0,000 |
| Quân – Loan | 0,287 | 0,402 | 0,000 | n/a |
| An – Quân | 0,367 | 0,365 | 0,000 | n/a |
| Quân – Khánh | 0,326 | 0,125 | 0,000 | n/a |
| **TB** | **0,479** | **0,292** | **0,500** | **0,333** |

Đọc: ≥ 0,8 tốt; < 0,6 cần sửa quy tắc. "n/a" = một bên chỉ dùng một giá trị nên kappa không xác định. `facing` = 1,000 ở mọi cặp; `area_type` không xác định (mỗi bên chỉ có 1 track `direct` khớp).

## 3. ID switch và flicker (chỉ số rà soát, chưa xác nhận bằng video)

| Cặp | ID mapping disagreement | Attribute transitions (flicker proxy) |
|---|---|---|
| An – Loan | 4 | 6 |
| Khánh – Loan | 0 | 4 |
| An – Khánh | 1 | 2 |
| Quân – Loan | 0 | 13 |
| An – Quân | 2 | 11 |
| Quân – Khánh | 1 | 9 |
| **Tổng** | **8** | **45** |

## 4. Ba điểm đồng thuận thấp nhất → đầu vào Task 5

1. **lane — F1 TB 0,30; κ position 0,50; κ style 0,33.** Khác nhau ở số vạch được vẽ (An 3, Quân 5, Loan 3, Khánh 3 track) và cách gán position/style; Quân gán position khác cả 3 người (κ = 0 ở mọi cặp có Quân). → **CR về điều kiện vẽ lane, mốc gán position và cách xác định style trên vạch mờ.**
2. **drivable — F1 TB 0,40.** An, Loan giữ 1 track drivable của pre-label (khớp nhau 100%); Khánh vẽ lại 1 direct + 1 alternative; Quân 1 direct + 1 alternative theo cách chia khác (F1 0 với cả 3 người). Quy tắc "drivable theo vai trò" chưa nói rõ biên của `direct` khi có dải phân cách, giao lộ không vạch, làn bên cạnh. → **CR số 1.**
3. **Thuộc tính biển và đèn — κ group biển TB 0,29, κ color đèn TB 0,48.** Box biển khớp khá (F1 0,54) nhưng gán nhóm khác nhau (κ âm ở 2 cặp); màu đèn khác nhau dù box đèn khớp (F1 đèn 0,88 ở cặp Quân–Khánh nhưng κ color 0,33). → **CR làm rõ ví dụ nhóm biển (cấm / hiệu lệnh / chỉ dẫn / biển phụ) và màu đèn khi chói, nhìn nghiêng.**

## 5. Kiểm "đồng thuận cao giả" (so với pre-label)

| Bản | F1 vs pre-label | drivable trùng pre-label (P) | lane trùng pre-label (P) | đèn trùng pre-label (P) | lệch polyline vs pre-label |
|---|---|---|---|---|---|
| An (v2) | 0,270 | 0,980 | 0,902 | 1,000 | 1,85 px |
| Quân (v2) | 0,181 | 0,080 | 1,000 | 0,451 | 0,16 px |
| Loan | 0,231 | 1,000 | 0,948 | 0,569 | 0,27 px |
| Khánh | 0,199 | 0,571 | 0,324 | 0,510 | 3,07 px |

- An và Loan cùng giữ nguyên track drivable của pre-label → drivable An–Loan khớp 100% do chung pre-label, không phải xem bài nhau.
- An giữ nguyên hình 4 track đèn của pre-label (đã xoá phần còn lại); lane của Quân và Loan gần như giữ nguyên hình pre-label (lệch < 0,3 px).

## 6. Việc tiếp theo
- ~~Loan: xoá track 14, 15~~ → đã quyết giữ: 2 track đèn bị che một phần suốt đời là nhãn hợp lệ theo CR-G03-05 (`check_tracks.py` đã sửa, chỉ còn cảnh báo review).
- Điền 1 dòng vào tab "Bảng đồng thuận" của Sheet lớp (F1 TB 0,461; κ color 0,479; κ group 0,292; ID disagreement 8; flicker proxy 45) khi có link.
- Task 5: triage 3 điểm trên (A người sai / B quy tắc mơ hồ / C không gán cũng đúng), ≥ 5 edge case, ≥ 3 form CR.
- Round 2: tính lại cùng chỉ số trên clip05 sau guideline v1 → IAA v1.

## 7. IAA v1 — sau guideline v1 và Round 2

Chi tiết và số từng cặp: `iaa_v1/IAA_v1_report.md`, `iaa_v1/Khanh_Quan.*` (Quân tính, Khánh kiểm lại bằng `scripts/iaa_video.py` cùng tham số v0, ra cùng số).

**Đầu vào:** `team_clip05_N4_R2_Khanh.xml` (Khánh sửa bản của An, 15 track) và `team_clip05_N4_R2_Quan.xml` (Quân sửa bản của Loan, 18 track, MD5 `1927f215…`), sửa độc lập theo guideline v1. Gold của An chỉ để tham chiếu, không vào IAA.

**So đúng cặp** (v1 chỉ có 1 cặp độc lập nên không so với trung bình 6 cặp của v0):

| | F1 tổng | drivable | lane | traffic_light | traffic_sign | lệch polyline (px) |
|---|---|---|---|---|---|---|
| v0 Quân – Khánh | 0,297 | 0,000 | 0,153 | 0,882 | 0,339 | 3,35 |
| **v1 Khánh – Quân** | **0,740** | **1,000** | 0,220 | 0,842 | **0,776** | 2,67 |

| κ | color (đèn) | group (biển) | position | style | facing |
|---|---|---|---|---|---|
| v0 Quân – Khánh | 0,326 | 0,125 | 0,000 | n/a | 1,000 |
| **v1 Khánh – Quân** | **0,827** | 0,428 | 1,000 | 1,000 | 0,498 |

ID mapping disagreement 1 → 0; flicker proxy 9 → 8 (chỉ số rà soát).

**So với gold (tham chiếu):** R2 Khánh F1 0,835; R2 Quân F1 0,810.

**Đọc kết quả**
- Tăng rõ ở đúng các điểm đã gửi CR: drivable 0 → 1,000 (CR-G03-01), κ color 0,33 → 0,83 và F1 biển 0,34 → 0,78 (CR-G03-03), κ position/style 0 → 1,0 (CR-G03-02).
- Còn thấp: lane F1 0,22 (Khánh vẽ vạch ngắn, chỉ f26–34; Quân vẽ dài tới đáy ảnh, khớp gold 0,949), κ group biển 0,43 (< 0,6), κ facing 0,50 (chưa rõ nguyên nhân).
- **Minh bạch về thời điểm:** cả hai bản R2 bỏ `alternative` và bản Quân vẽ lại `direct` sau khi đối chiếu ảnh theo CR-G03-01 và sau khi gold đã có. F1 tổng của cặp qua các lần sửa: 0,532 → 0,599 → **0,740** (số chính thức). Mức tăng drivable vì vậy phản ánh việc áp đúng CR-G03-01 sau kiểm chéo, không phải hai người tự đồng thuận ngay lần đầu.
- 5 CR (và CR-G03-06) còn chờ coach; quy tắc nào bị Reject thì tính lại.

## 8. Việc tiếp theo (sau v1)
- Lane: vẫn là lớp đồng thuận thấp nhất → ứng viên cho guideline v2 (độ dài vạch cần vẽ, vạch xa).
- Biển: κ group 0,43 → xem lại các biển `warning`/`other` mà gold chốt `prohibitory`/`mandatory`.
- Điền dòng v1 vào tab "Bảng đồng thuận" của Sheet lớp.
