# Pre-label report — Day 20 (Task 2)

## 1. Model và cách chạy

| Mục | Giá trị |
|---|---|
| Script | `scripts/prelabel_video.py` (Quân), chạy trên GPU RTX 3080 Laptop 16 GB, torch 2.14 + CUDA 13, transformers 5.8 |
| Phát hiện | `facebook/mask2former-swin-large-mapillary-vistas-semantic` trên keyframe mỗi 5 frame (0, 5, …, 45, 49). Lớp Mapillary → nhãn: lane = 24; drivable = 13, 14; traffic_light = 48; traffic_sign = 49, 50 |
| Giữ ID / lan mask | `facebook/sam2.1-hiera-large` lan mask qua cả 50 frame; nối track bằng IoU ≥ 0,1; che tối đa 10 frame (`occluded`), quá 10 frame thì `outside` |
| Thuộc tính | Không suy ra từ ảnh: lấy mặc định từ `configs/labels_v0.json` (đèn `color=unknown`, biển `group=other`, lane `L1/solid/white`, drivable `direct`) → người gán phải sửa toàn bộ thuộc tính |
| Đầu ra | `cvat_export/team_<clip>_prelabel.xml` (CVAT for video 1.1) + `cvat_export/prelabel_run_<clip>.json` |
| Đổi riêng 2 clip | clip04_N2 và clip06_N6 có nhiều vật thể làm đầy 16 GB VRAM (chạy > 30 phút chưa xong). Thêm tuỳ chọn `--sam2-batch 15` (lan mask theo nhóm 15 vật thể, giải phóng VRAM giữa các nhóm); vẫn SAM 2.1 large, kết quả vẫn lan từng frame |

| Clip | Track pre-label | Thời gian (s) | SAM (s) | `--sam2-batch` |
|---|---|---|---|---|
| clip01_C01 | 62 | 203 | 170 | – |
| clip02_C07 | 35 | 140 | 114 | – |
| clip03_C03 | 105 | 323 | 285 | – |
| clip04_N2 | 162 | 333 | 294 | 15 |
| clip05_N4 (overlap) | 71 | 206 | 177 | – |
| clip06_N6 | 89 | 297 | 258 | 15 |
| clip07_N5 | 31 | 205 | 151 | – |
| **Tổng** | **555** | **1 707 (~28 phút)** | | |

## 2. Accept / edit / delete / missed theo track (bản Round 1 đã nộp)

Đếm bằng `scripts/prelabel_acceptance.py` (khớp track theo IoU ≥ 0,5; lane ≥ 1/6). CVAT đánh số lại ID khi export nên trước khi so, ID của bản đã sửa được đổi sang dải khác để script khớp theo hình, không khớp nhầm theo số ID.

| Clip | Người gán | accept | edit | delete | missed |
|---|---|---|---|---|---|
| clip01_C01 | An | 0 | 3 | 59 | 2 |
| clip02_C07 | Loan | 0 | 2 | 33 | 3 |
| clip03_C03 | Quân | 4 | 19 | 82 | 4 |
| clip04_N2 | An | 1 | 17 | 144 | 6 |
| clip05_N4 | An | 0 | 14 | 57 | 1 |
| clip05_N4 | Loan | 1 | 10 | 60 | 5 |
| clip05_N4 | Quân | 5 | 8 | 58 | 9 |
| clip05_N4 | Khánh | 0 | 12 | 59 | 5 |
| clip06_N6 | Loan | 0 | 4 | 85 | 0 |
| clip07_N5 | Khánh | 1 | 5 | 25 | 7 |
| **Tổng (10 bản)** | | **12 (1,6 %)** | **94 (12,2 %)** | **662 (86,2 %)** | **42** |

Tỉ lệ tính trên 768 track pre-label đã đối chiếu.

| Lớp | accept | edit | delete | missed |
|---|---|---|---|---|
| lane | 4 | 21 | 173 | 2 |
| drivable | 6 | 6 | 187 | 7 |
| traffic_light | 0 | 22 | 126 | 11 |
| traffic_sign | 2 | 45 | 176 | 22 |

### 10 track đầu của clip07_N5 (theo yêu cầu Task 2)

| Track pre-label | Lớp | Kết quả |
|---|---|---|
| 1 | drivable | accept |
| 2, 3, 4 | drivable | delete (mảnh vụn của cùng mặt đường) |
| 5, 6, 7, 8, 9 | traffic_light | delete |
| 10 | traffic_light | edit |

→ 1 accept · 1 edit · 8 delete; ID mapping disagreement trước khi sửa (proxy, `iaa_video.py` pre-label vs bản cuối): 0 ở clip07, 9 ở clip05 (Loan), 13 ở clip04 (An).

## 3. Model hỏng ở đâu

1. **Bỏ sót biển nhỏ và bảng chỉ dẫn (22 missed).** Ví dụ: bảng xanh BUS STOP clip04 (~f25), biển tròn cấm rẽ clip04 (~f45), biển nhỏ dưới bảng tên đường clip06 (f0). Lớp traffic_sign của Mapillary bắt biển to, rõ; bỏ qua biển < ~12 px và bảng chữ.
2. **Bỏ sót đèn người đi bộ và đèn phụ (11 missed).** Ví dụ clip07: đèn người đi bộ và 3 cụm đèn phụ phải vẽ thêm tay. Model chỉ có một lớp đèn, không phân biệt `type`.
3. **Không suy ra thuộc tính.** Mọi đèn `color=unknown`, mọi biển `group=other`, mọi lane `L1/solid` → 100 % thuộc tính phải sửa tay; đây cũng là nguồn bất đồng κ group/color ở IAA v0.

Lỗi thừa (lý do delete 86 %):
- **drivable vỡ mảnh:** mặt đường bị tách 11–58 track mỗi clip (clip04: 58, clip06: 54) và mọi mảnh đều `direct`.
- **tách ID:** cùng một đèn/biển bị tách 2–4 track (clip03: 48 track đèn; clip05: 4 track cho 1 đèn).
- **nhận nhầm:** ô "SUBSCRIBED" của YouTube thành biển và drivable (clip07 f0–17); mũ/kính xe máy thành biển (clip07 f26–40); mặt sau vỏ đèn đổi màu liên tục.
- **không thấy lane ở giao lộ không vạch** (clip07: 0 lane, đúng theo quy tắc A05).

## 4. Quyết định cho Round 1

Dùng pre-label làm điểm bắt đầu **chỉ cho vị trí** (box đèn/biển, hình lane): giữ track đúng vị trí, sửa keyframe, xoá mảnh vụn và track trùng, vẽ thêm vật bị sót, **gán lại toàn bộ thuộc tính**. Không dùng thẳng làm nhãn: accept chỉ 1,6 % và 86 % track phải xoá.
