# Báo cáo đồng thuận (IAA) — overlap clip05_N4

> **IAA v0 — đủ 4 annotator, 6 cặp.** Công cụ: `scripts/iaa_video.py` (box/polygon khớp IoU ≥ 0,5 bằng Hungarian; polyline khớp khi lệch ≤ 5 px). Kết quả từng cặp: `iaa_v0/<A>_<B>.md|json|txt`.
> **Khai báo AI:** bản clip05 của Khánh do AI (Claude) sửa toàn bộ theo yêu cầu của Khánh (Khánh duyệt lại trên CVAT). Các cặp có Khánh đánh dấu `*`; số liệu "chỉ người" tính trên 3 cặp An–Quân, An–Loan, Quân–Loan.

## 1. F1 theo cặp và theo lớp

| Cặp | F1 tổng | drivable | lane | traffic_light | traffic_sign | lệch polyline (px) |
|---|---|---|---|---|---|---|
| An – Quân | 0,575 | 0,048 | 0,575 | 1,000 | 0,893 | 0,00 |
| An – Loan | 0,446 | 0,000 | 0,364 | 0,697 | 0,583 | 0,91 |
| Quân – Loan | 0,459 | 0,356 | 0,344 | 0,697 | 0,520 | 0,83 |
| An – Khánh* | 0,318 | 0,000 | 0,220 | 0,882 | 0,354 | 3,26 |
| Quân – Khánh* | 0,350 | 0,323 | 0,175 | 0,882 | 0,319 | 3,14 |
| Loan – Khánh* | 0,577 | 0,709 | 0,238 | 0,752 | 0,611 | 3,41 |
| **TB 6 cặp** | **0,454** | **0,239** | **0,319** | **0,818** | **0,547** | 1,93 |
| **TB chỉ người (3 cặp)** | **0,493** | **0,135** | **0,428** | **0,798** | **0,665** | 0,58 |

Lệch polyline chỉ tính trên các cặp lane đã khớp; cả 6 cặp đều ≤ 5 px (ngưỡng Day 11).

## 2. Cohen's kappa thuộc tính (trên các cặp nhãn đã khớp)

| Cặp | color (đèn) | group (biển) | position (lane) | style (lane) | facing | area_type |
|---|---|---|---|---|---|---|
| An – Quân | 1,000 | 1,000 | 0,638 | n/a | 1,000 | n/a |
| An – Loan | 0,393 | 0,402 | 1,000 | 0,000 | 1,000 | n/a |
| Quân – Loan | 0,402 | 0,402 | 0,794 | 0,000 | 1,000 | n/a |
| An – Khánh* | 0,356 | 0,125 | 0,610 | n/a | 1,000 | n/a |
| Quân – Khánh* | 0,392 | 0,125 | 0,230 | n/a | 1,000 | 0,000 |
| Loan – Khánh* | 0,307 | −0,093 | 1,000 | 0,000 | 1,000 | n/a |
| **TB** | **0,475** | **0,327** | **0,712** | 0,000 | 1,000 | — |

Đọc: ≥ 0,8 tốt; < 0,6 cần sửa quy tắc. "n/a" = một bên chỉ dùng một giá trị nên kappa không xác định.

## 3. ID switch và flicker (chỉ số rà soát, chưa xác nhận bằng video)

| Cặp | ID mapping disagreement | Attribute transitions (flicker proxy) |
|---|---|---|
| An – Quân | 3 | 21 |
| An – Loan | 0 | 8 |
| Quân – Loan | 2 | 21 |
| An – Khánh* | 1 | 4 |
| Quân – Khánh* | 3 | 17 |
| Loan – Khánh* | 0 | 4 |

## 4. Ba điểm đồng thuận thấp nhất → đầu vào Task 5

1. **drivable — F1 TB 0,24 (chỉ người 0,14).** Mỗi người chia vùng đi được một kiểu: An 2 track, Quân giữ nguyên 10 track `direct` của pre-label, Loan 1 track, Khánh 1 direct + 1 alternative. Quy tắc "drivable theo vai trò" chưa nói rõ cách xử lý giao lộ, dải phân cách, làn bên cạnh → **ứng viên CR số 1.**
2. **lane — F1 TB 0,32; κ style = 0.** Khác nhau ở số vạch được vẽ và style (liền/đứt); position thì khá đồng thuận (κ TB 0,71). → **CR về điều kiện vẽ lane + cách xác định style trên vạch mờ.**
3. **Thuộc tính biển và đèn — κ group biển TB 0,33, κ color đèn TB 0,48.** Box khớp (F1 đèn 0,82) nhưng gán nhóm biển và màu đèn khác nhau (kiểu lỗi "kappa thấp nhưng F1 cao" trong đề). → **CR làm rõ ví dụ nhóm biển (cấm / hiệu lệnh / chỉ dẫn / biển phụ) và màu đèn khi chói/nhìn nghiêng.**

## 5. Kiểm "đồng thuận cao giả" (so với pre-label)

| Bản | F1 vs pre-label | lane giữ nguyên hình pre-label | drivable trùng pre-label |
|---|---|---|---|
| An | 0,146 | 44/44, lệch 0,00 px | 8/100 |
| Quân | 0,374 | 109/109, lệch 0,00 px | 231/231 |
| Loan | 0,231 | 73/77, lệch 0,27 px | 50/50 |
| Khánh* | 0,199 | 24/74, lệch 3,07 px | 52/91 |

- **An – Quân trùng tuyệt đối** ở đèn (51/51, κ color 1,000), biển (184/184 biển của An có trong bản Quân) và lane (lệch 0,00 px) → đúng dấu hiệu "đồng thuận cao giả" đề cảnh báo (cùng giữ nguyên pre-label hoặc cùng xuất phát từ một file). Cần An và Quân xác nhận làm độc lập và ghi ≥ 2 chỗ đã sửa so với pre-label.
- Lane của An, Quân, Loan gần như giữ nguyên hình học pre-label (lệch 0–0,27 px).

## 6. Việc tiếp theo
- Điền 1 dòng vào tab "Bảng đồng thuận" của Sheet lớp (F1 TB 0,454; κ color 0,475; κ group 0,327; ID disagreement 9; flicker proxy 75).
- Task 5: triage 3 điểm trên (A người sai / B quy tắc mơ hồ / C không gán cũng đúng), ≥ 5 edge case, ≥ 3 form CR.
- Round 2: tính lại cùng chỉ số trên clip05 sau guideline v1 → IAA v1.
