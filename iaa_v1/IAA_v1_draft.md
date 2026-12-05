# IAA v1 — clip05_N4 sau Round 2 (BẢN NHÁP, chờ Quân duyệt)

Công cụ: `scripts/iaa_all_pairs.py` → `scripts/iaa_video.py` (box/polygon khớp IoU ≥ 0,5; polyline lệch ≤ 5 px). Kết quả từng cặp: `iaa_v1/Khanh_Quan.*`, `Khanh_gold.*`, `Quan_gold.*`.

**Đầu vào:** `team_clip05_N4_R2_Khanh.xml` (Khánh sửa bản của An, 16 track) và `team_clip05_N4_R2_Quan.xml` (Quân sửa bản của Loan; đã gỡ `alternative` theo v1 nên còn 18 track), sửa độc lập theo guideline v1 (nháp, coach chưa duyệt CR). Gold của An (`team_clip05_N4_gold.xml`, 19 track trong file; ghi chú nói 16) chỉ dùng làm tham chiếu, không dùng để tính IAA giữa hai annotator.

## 1. Cặp R2 độc lập: Khánh – Quân (v1) so với cùng cặp ở v0

| | F1 tổng | drivable | lane | traffic_light | traffic_sign | lệch polyline (px) |
|---|---|---|---|---|---|---|
| v0 Quân – Khánh | 0,297 | 0,000 | 0,153 | 0,882 | 0,339 | 3,35 |
| **v1 Khánh – Quân** | **0,567** | 0,000 | 0,220 | 0,842 | 0,776 | 2,67 |

| κ | color (đèn) | group (biển) | position | style | facing |
|---|---|---|---|---|---|
| v0 Quân – Khánh | 0,326 | 0,125 | 0,000 | n/a | 1,000 |
| **v1 Khánh – Quân** | **0,827** | **0,428** | 1,000 | 1,000 | 0,498 |

ID mapping disagreement: v0 = 1, v1 = 0. Attribute transitions (flicker proxy): v0 = 9, v1 = 8 (chỉ số rà soát, chưa xác nhận bằng video).

Lưu ý khi so sánh: v0 là 6 cặp (TB F1 0,461), v1 chỉ có **1 cặp độc lập** nên không so được với trung bình v0; so đúng cặp Quân–Khánh như trên. Hai bản R2 xuất phát từ hai bản gốc khác nhau (An và Loan), nên độ đồng thuận bị ảnh hưởng bởi chỗ chưa sửa so với bản gốc.

## 2. So với gold (tham chiếu, không phải IAA)

| Bản | F1 tổng | drivable | lane | đèn | biển | κ group | κ color |
|---|---|---|---|---|---|---|---|
| R2 Khánh – gold | 0,790 | 0,714 | 0,260 | 0,930 | 0,913 | 0,454 | 1,000 |
| R2 Quân – gold | 0,681 | 0,000 | 0,949 | 0,780 | 0,737 | 1,000 | 0,847 |

## 3. Đọc kết quả

- **Tăng rõ:** κ color 0,33 → 0,83; F1 biển 0,34 → 0,78; F1 tổng 0,30 → 0,57; κ position/style = 1,000 (v0: 0).
- **Vẫn thấp: drivable F1 = 0**, kể cả sau khi Quân gỡ `alternative` (bản đầu có thêm 1 `alternative` lệch CR-G03-01 vì R1/R2 là vạch đứt). Nguyên nhân còn lại: `direct` của Quân hẹp một làn, của Khánh (và gold) phủ toàn phần đường cùng chiều; IoU không đạt 0,5 ở frame nào. Khánh còn 1 `alternative` bên trái mà gold bỏ.
- **Vẫn thấp: lane F1 0,22.** Quân vẽ lane dài tới đáy ảnh (khớp gold 0,949); Khánh vẽ ngắn và chỉ f26–34 (F1 với gold 0,26). Hai bên khác nhau ở độ dài vạch, không phải ở vai trò (κ position = 1,0).
- **κ group biển 0,43** vẫn dưới 0,6: theo ghi chú gold của An, Khánh gán `warning`/`other` ở các biển mà gold chốt `prohibitory`/`mandatory` (chưa tự kiểm lại).
- **κ facing 0,50:** còn thấp, chưa tìm nguyên nhân (cần xem các cặp biển/đèn khớp nhau mà `facing` khác).

## 4. Chưa xác nhận
- Chưa xem video để kiểm các cặp lệch; số liệu chỉ từ `iaa_video.py`.
- CR-G03-01…05 còn "chờ coach": nếu coach đổi quy tắc, drivable, group biển và màu đèn cần tính lại.
