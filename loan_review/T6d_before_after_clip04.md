# T6d — QA clip04_N2 qua 4 vòng (dùng cho slide 5)

Ảnh gốc: `E:/Day20_data/frames/clip04_N2/clip04_N2_NNN.png` (frame hiển thị = XML + 1). Đối chiếu theo nhãn + frame + hình, không theo track ID (ID đã đổi nhiều lần).

| Vòng | Export (commit) | Mẫu | PASS | Minor | Major | Severe | Chưa xác minh | Quyết định |
|---|---|---|---|---|---|---|---|---|
| 1 | 3e550c4 (04/12) | Mẫu 1: 60 shape, seed 20 | 43 | 0 | 13 (21,7%) | 0 | 4 | Rework |
| 2 | 5c78241 | Mẫu 1 (kiểm lại 17 shape có vấn đề) | 54 | 0 | 2 (3,33%) | 0 | 4 | Hold |
| 3 | c4560f3 | Mẫu 1 | 56 | 0 | 4 (6,67%) | 0 | 0 | Rework |
| 4 | 84d7a5c (05/12 11:56) | **Mẫu 2**: 60 shape mới, seed 20 trên export mới | 57 | 0 | 3 (5,00%) | 0 | 0 | **Hold** |

**Giới hạn so sánh:** vòng 1–3 dùng cùng một mẫu; vòng 4 dùng mẫu khác (28/60 shape trùng theo clip + frame + track ID, nhưng ID clip04 đã đổi nên chỉ mang tính tham khảo; phân bố lớp cũng khác). Vì vậy **không kết luận "lỗi giảm từ 13 xuống 3"**. Kết quả vòng 4 chỉ là ước lượng độc lập trên mẫu 2, và 5,00% đúng bằng ngưỡng (không vượt).

## Đối chiếu mẫu 1 (cũ) trên XML mới 84d7a5c

| Nhóm shape mẫu 1 | Kết quả trên bản mới |
|---|---|
| T1 ×9, T9 ×2 (bộ đếm ngược) | Hình không đổi, vẫn PASS |
| T12 (color), T24 (trước là T16/T27, biển tam giác) | Vẫn PASS, lỗi cũ không tái phát |
| S050 T13 mandatory | Nay `information`, xác nhận ảnh (biển chữ nhật xanh làn xe buýt) → PASS |
| S034–S036 T15 alternative | **Không còn** (An xoá đúng CR-G03-01; T0 direct không đổi) → không tính PASS, không tính lỗi |
| S052 T2 mandatory, S049 T10 other | Nay `information`. Ở R1–R3 tôi chấm PASS khi còn mandatory/other (nhận định lỏng): ghi nhận là lỗi bị bỏ sót, đã được sửa |
| 43 shape còn lại | Không đổi nội dung |

Tức mẫu 1 trên bản mới: 57 shape chấm được, 57 PASS, 3 shape không còn. Chi tiết từng dòng: `loan_review/qc2_sheet_mau1_vong1-4.csv`.

## Xác minh từng chỉnh sửa của An (ảnh gốc)

| Chỉnh sửa | Kết quả | Bằng chứng |
|---|---|---|
| T13/T7 → information (cùng T2, T10, T17) | Đúng | Ảnh 010, 045, 042: biển chữ nhật xanh (3 làn, làn xe buýt, xe con); T7 bị cột che một phần (occluded), f46 chỉ thấy dải ≈ 3 px |
| Xoá T15 alternative | Đúng | Không còn `alternative` trong file; polygon T0 direct 50 frame giống hệt c4560f3 nên không mất vùng direct |
| Đèn f0–2 → red | Đúng | Ảnh 001–003: đèn đỏ sáng. Ngoài mẫu: ảnh 004 (XML f3) gán green nhưng thấy bóng xanh chưa sáng, box còn dính mép bộ đếm |
| Tách cụm 3 biển | Đúng | T26 (cấm đỗ, f43–49), T27 (cấm, f43–49), T28 (supplementary, f47–49): mỗi đối tượng một box, đúng group, không chồng, không đứt |
| Biển phụ | Đúng | T25 supplementary f26–49 (24 frame liên tục, cao ≥ 9 px) dưới T24 warning; không trùng box |
| T12 green, T16 trùng | Không tái phát | T12 green 4/4; chỉ còn một track tam giác (T24) |

## Lỗi còn lại (Major trong mẫu 2)

| Mẫu | Đối tượng | Lỗi | Bằng chứng |
|---|---|---|---|
| M2-S046 | T11 f40 | color=unknown, bóng xanh sáng rõ | Ảnh 040 phóng 7× |
| M2-S047 | T9 f38 | như trên | Ảnh 038 |
| M2-S048 | T9 f39 | như trên | Ảnh 039 |

Ngoài mẫu (không tính vào 60 shape, cùng kiểu lỗi): T9 ảnh 38–40 (3 shape) và T11 ảnh 40–45 (6 shape) đều `unknown` dù bóng xanh sáng (ảnh 042–044 không bị che). Nếu An sửa cả hai track, mẫu 2 sẽ về 0 Major. Cần An xem lại: T1 ảnh 004; T7 ảnh 046.

## Việc An cần làm
1. T9 (XML f37–39) và T11 (XML f39–44): đổi color sang green (hoặc nêu lý do giữ unknown).
2. T1 XML f3: xem lại color và box còn dính bộ đếm.
3. T7 f46: box so với phần thấy được.

## Bối cảnh IAA v1 hiện hành (không ảnh hưởng kết quả QA)

IAA v1 chính thức (`iaa_v1/IAA_v1_report.md`, f49c7eb; R2 Quân 18 track, MD5 `1927f215…`), cặp độc lập Khánh–Quân so với v0 cùng cặp: F1 0,297 → 0,740; drivable 0,000 → 1,000; lane 0,153 → 0,220; đèn 0,882 → 0,842; biển 0,339 → 0,776; κ color 0,326 → 0,827; κ group 0,125 → 0,428; κ facing 1,000 → 0,498. Mới 1/6 cặp. IAA tăng không làm đổi QA vòng 4: PASS 57, Major 3 (5,00%), Severe 0 → Hold.
