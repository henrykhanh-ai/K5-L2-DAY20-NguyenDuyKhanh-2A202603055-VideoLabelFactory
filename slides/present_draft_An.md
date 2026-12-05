# Nháp slide 1, 2, 4 (An) — chuyển vào `present_outline.md` / `present.pdf`

Số liệu lấy từ `prelabel_report.md`, `iaa_report.md`, `triage/T5b_CR_official_forms.md`. Slide 3 và 5 điền sau khi có gold, IAA v1, QA Round 2.

## Slide 1 — Clip và pre-label (≈ 45 s)

- Clip nhận: 7 clip dashcam 10 s, 5 fps, 50 frame (Hà Nội, TP.HCM); đường có vạch, giao lộ có đèn, dải phân cách đỏ-trắng, nhiều biển. Overlap: `clip05_N4`.
- 4 lớp: `lane` (IAA thấp nhất, cần quy tắc), `drivable`, `traffic_light` (thuộc tính đổi theo thời gian), `traffic_sign` (biển cấm, cảnh báo). Không gán xe, người, vỉa, crosswalk.
- Model: Mask2Former (Mapillary Vistas) trên keyframe mỗi 5 frame + SAM 2.1 lan mask qua 50 frame; 555 track pre-label cho 7 clip, ~28 phút chạy.
- Kết quả trên 768 track đối chiếu: **accept 1,6 % · edit 12,2 % · delete 86,2 % · missed 42**.

| Lớp | accept | edit | delete | missed |
|---|---|---|---|---|
| lane | 4 | 21 | 173 | 2 |
| drivable | 6 | 6 | 187 | 7 |
| traffic_light | 0 | 22 | 126 | 11 |
| traffic_sign | 2 | 45 | 176 | 22 |

- Model bỏ sót nhiều nhất: biển nhỏ và bảng chữ (22 missed), đèn người đi bộ và đèn phụ (11 missed). Mọi thuộc tính phải gán tay (đèn `unknown`, biển `other`).
- Quyết định: dùng pre-label chỉ để lấy vị trí; gán lại 100 % thuộc tính.

## Slide 2 — Quy trình và phân vai (≈ 45 s)

- Round 1: An, Loan gán clip riêng; Quân Reviewer/QA; Khánh Guideline owner. Cả 4 gán `clip05_N4` độc lập. Round 2 đổi vai: An Reviewer (chốt team-gold), Quân Guideline owner, Loan và Khánh Annotator.
- Sơ đồ 6 bước: guideline v0 → pre-label → gán độc lập → IAA v0 → triage + form CR → QA + quyết định.
- Điều làm khác: IAA phát hiện bản clip05 của An và Quân gần như trùng nhau (drivable F1 0,99; đèn 51/51 trùng; biển 184/184 trùng). Nhóm cho An làm lại từ pre-label, Quân sửa bản mình. Sau đó An v2 so với An v1 F1 0,337; An v2 so với Quân v2 F1 0,307, nên coi là độc lập.
- Kết quả IAA v0 (6 cặp): F1 TB 0,461; drivable 0,403; lane 0,298; đèn 0,528; biển 0,537.

## Slide 4 — 2 edge case tiêu biểu (≈ 60 s)

- **EC-1 · drivable ở giao lộ không vạch** (clip05_N4 f0–49, ca T5a-01): hai cách đọc "làn đang đi". Loan, An: 1 `direct` phủ cả mặt đường cùng chiều. Quân: `direct` hẹp + `alternative` phải. Khánh: `direct` + `alternative` trái. Hệ quả: drivable F1 TB 0,40; Quân so với 3 người = 0,00. Form **CR-G03-01**: `direct` = toàn phần đường cùng chiều; `alternative` chỉ khi có vạch làn liền; giao lộ không vạch không có `alternative`. Kết quả duyệt: chờ coach. Ảnh: `triage/evidence/c1_drivable_f25.png`.
- **EC-2 · đèn mặt sau bị che suốt đời** (clip05_N4 f32–35, Loan track 14/15, ca T5a-10): `check_tracks.py` coi `occluded` là "không thấy" nên báo QCV-21 major cho nhãn hợp lệ (nguy cơ xoá nhầm); Quân và Khánh không vẽ cụm này. Form **CR-G03-05**: `occluded` = bị che một phần nhưng vẫn thấy; track `occluded` suốt đời vẫn hợp lệ nếu phần thấy ≥ 8 px cao; chỉ `outside` mới là không thấy. Kết quả duyệt: chờ coach. Ảnh: `triage/evidence/c8_backlights_f33.png`.
- 5 form CR chính thức: G03-01 drivable · -02 lane (color, style, vạch mờ) · -03 màu đèn và nhóm biển · -04 overlay/logo · -05 `occluded` suốt đời. Cả 5 ở trạng thái "chờ coach" tại lần đọc gần nhất; điền lại cột duyệt trước khi present.
