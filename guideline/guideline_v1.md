# Guideline Road video v1 · Nhóm Day 20

> Kế thừa v0. Mỗi chỗ sửa đánh dấu `[CR-G03-xx]`, có 1 dòng tương ứng trong `changelog.md` (form, bằng chứng, trạng thái duyệt).

| Mục | Nội dung |
|---|---|
| Phiên bản | v1 (nháp), 2026-12-04. Kế thừa v0; Danh sách lớp theo Road v2.0; quy tắc vẽ theo Road v1.0 (Day 11) |
| Người giữ | Khánh. Từ sau khi chốt v0, mọi thay đổi đi qua form CR-…, coach duyệt, ghi `changelog.md` → v1 |
| Dữ liệu | 7 clip chính + 2 dự phòng, dashcam Hà Nội / TP.HCM, CC BY (An thu thập, `slides/CREDITS.md`) · 10 s · 5 fps · 1280 × 720 px · 50 frame/clip · CVAT track mode, frame step 1 |
| Phạm vi | Chỉ 4 lớp dưới đây. Không gán xe, người, road_curb, crosswalk, stop_line, road_arrow, road_text |

## 1. Lớp, đơn vị track, thuộc tính

| Lớp | Vẽ gì · một track là gì | Thuộc tính (★ = đổi được theo frame) | Lý do chọn |
|---|---|---|---|
| `lane` | Polyline trên tâm vệt sơn, gần → xa. **Chỉ vẽ khi vệt sơn dài ≥ 20 px và thấy ở ≥ 3 frame liên tiếp; vạch mờ còn thấy vệt thì vẫn vẽ.** `[CR-G03-02]` Một track = một vạch sơn; vạch đứt là một polyline; vạch đôi là một polyline giữa hai nét (`kind=double`) | position★ L1/R1/L2/R2/other · style★ solid/dashed · color white/yellow/other · kind single/double | clip01, 02 (CREDITS); lớp đồng thuận thấp nhất ở IAA v0 (F1 0,30) |
| `drivable` | Polygon "đi được nếu đường trống", phủ cả phần bị xe che. Track theo **vai trò so với xe**: 1 track `direct` và tối đa 1 track `alternative` mỗi bên. **`direct` = toàn bộ phần đường cùng chiều giữa mép phải đường và dải phân cách / vạch tim; chỉ tách `alternative` khi có vạch làn liền nhìn thấy. Giao lộ không vạch: `direct` phủ vùng xe sẽ đi qua để tới làn ra, không gán `alternative`. Camera cố định: 1 `direct` = mặt đường đi được trong khung, tối đa 1 `alternative` mỗi bên cho nhánh rẽ.** `[CR-G03-01]` | area_type direct/alternative | Có ở cả 7 clip; IAA v0 F1 0,40 |
| `traffic_light` | Box sát vỏ cụm đèn cao ≥ 8 px, không gồm cần treo và bộ đếm ngược. Một track = một cụm | color★ red/yellow/green/off/unknown · type vehicle/pedestrian/beacon · facing front/side/back | clip03, 05, 07, C08, C09; có thuộc tính đổi theo thời gian |
| `traffic_sign` | Box sát mép tấm biển cao ≥ 8 px, không gồm cột. Một tấm = một track; biển phụ có box riêng | group prohibitory/mandatory/warning/information/supplementary/other · facing front/side/back | clip04, 05, 06, 07, C08 (biển cấm, cảnh báo) |

Định nghĩa:

- **position:** L1/R1 là hai vạch sát hai bên làn xe đang đi, L2/R2 là vạch kế tiếp ra ngoài. Mốc đo: **điểm gần đáy ảnh nhất còn thấy của vạch** so với đường dọc giữa ảnh (x = 640). Khi chuyển làn, đổi position ở frame đầu tiên điểm đó sang hẳn nửa kia. Camera lệch tâm rõ, hoặc điểm gần đáy của vạch xa (y < 600) nằm sát x = 640: **gán theo vai trò so với làn xe đang đi, không theo mốc x**. `[CR-G03-02]`
- **style:** `dashed` khi trong cùng một frame thấy ≥ 2 vệt sơn cách nhau trên cùng một đường; ngược lại `solid`. `[CR-G03-02]`
- **color (lane):** lấy theo đoạn vạch rõ nhất trong cả track, không theo frame bị chói hay có bóng; còn thấy sắc vàng ở đoạn rõ nhất thì `yellow`; vẫn không phân biệt được thì `other`; `color` cố định cả track. `[CR-G03-06]`
- **direct/alternative:** chuyển làn không mở ID mới; hình `direct` đi theo làn xe đang đi. Không gán `drivable` cho vỉa hè, lề, dải đỗ, vùng cấm, làn ngược chiều, thân xe mình. Không khoét lỗ quanh xe khác hay chữ/logo trên video. **Dải phân cách, bồn cây, vỉa đỏ-trắng luôn nằm ngoài polygon.** `[CR-G03-01]`
- **color (đèn):** màu đèn tròn chính đang sáng; chỉ có mũi tên sáng thì lấy màu mũi tên. `off` = thấy rõ mặt đèn, không đèn nào sáng; `unknown` = không xác định được trạng thái (nhìn ngang/sau, bị che, chói, mờ). **Chỉ gán màu khi phần bóng sáng cao ≥ 3 px; mặt sau cụm đèn luôn `facing=back, color=unknown`.** `[CR-G03-03]`
- **group (biển):** theo chức năng QCVN 41: cấm = prohibitory, hiệu lệnh = mandatory, nguy hiểm và cảnh báo = warning, chỉ dẫn = information, biển phụ = supplementary. Chưa đủ bằng chứng = `other`, không đoán. **Ví dụ:** cấm = tròn viền đỏ nền trắng (cấm đi ngược chiều, cấm quay đầu, cấm đỗ); hiệu lệnh = tròn nền xanh; cảnh báo = tam giác viền đỏ nền vàng / tam giác ngược (giao nhau với đường ưu tiên); chỉ dẫn = vuông/chữ nhật xanh, **gồm bảng tên đường**; mặt sau biển luôn `group=other, facing=back`. `[CR-G03-03]` Frame sau thấy rõ thì sửa `group` cho **cả track**.
- **facing** (đèn, biển) lấy ở frame đầu tiên thấy rõ, giữ nguyên cả track.

## 2. Năm quy tắc video (N = 10 frame, tức 2 s ở 5 fps)

1. **ID ổn định.** Một vật thật = một ID trong một cảnh. `lane` giữ ID theo vạch sơn, không theo position. `drivable` giữ ID theo vai trò, không tách/gộp track khi xe che mặt đường.
2. **Bị che.** Che một phần, hoặc che hoàn toàn **≤ N frame liên tiếp**: giữ ID, bật `occluded` trên đúng các frame bị che, tắt ở frame thấy lại; **`occluded` = bị che một phần nhưng vẫn thấy vật; track có thể `occluded` suốt đời nếu phần thấy được đạt ngưỡng (đèn/biển ≥ 8 px cao) — đó vẫn là nhãn hợp lệ, không xoá** `[CR-G03-05]`; hình trong đoạn che lấy theo nội suy giữa hai keyframe hai đầu. Chỉ nối ID khi vật thấy lại ở vị trí và hình dạng khớp hướng chuyển động; không chắc là cùng vật thì mở ID mới và ghi edge case. Che hoàn toàn **> N frame**: `outside` ở frame đầu tiên mất hẳn, thấy lại thì mở ID mới. Ví dụ: thấy cuối f10, khuất f11–f20, thấy lại f21 → 10 frame, giữ ID; khuất f11–f21 → 11 frame, ID mới.
3. **Kết thúc track.** `outside` ở frame đầu tiên vật ra khỏi ảnh hoặc nhỏ dưới ngưỡng vì ở xa (đèn, biển < 8 px cao; lane < 20 px dài). Cắt cảnh: kết thúc **mọi** track ở frame đầu của cảnh mới, không nội suy qua chỗ cắt.
4. **Bắt đầu track.** Ở frame đầu tiên vật đạt ngưỡng; sau cắt cảnh; sau lần che > N. Không mở ID mới khi vật chỉ di chuyển, đổi hình hoặc đổi style.
5. **Thuộc tính ★ theo thời gian.** Đổi giá trị **tại đúng frame trạng thái thật đổi**; không gán lại từng frame (flicker, QCV-22). Màu đèn đổi chỉ 1–2 frame rồi trở lại màu cũ: lỗi camera, giữ màu cũ. Đổi ≥ 3 frame là đổi thật; **đổi ở 1–2 frame cuối clip mà không quay lại màu cũ cũng tính là đổi thật** `[CR-G03-03]`; đèn vàng nhấp nháy đều: `yellow` cả đoạn. Thuộc tính không có ★ cố định cả track.

**Cách làm trong CVAT:** ưu tiên sửa pre-label (sửa keyframe, để CVAT nội suy); xoá nhãn sai và vẽ thêm vật model bỏ sót. Keyframe khoảng 5 frame một lần và ở chỗ vật đổi hướng, bị che, vào/ra ảnh, đổi thuộc tính. Xem lại **mọi frame**, kể cả frame nội suy; giữ thứ tự đỉnh polyline gần → xa. Lệch tâm vạch ≤ 5 px.

## 3. Ca khó đã gặp ở Day 11 (Road v1.0) → xử lý trong v0

| Ca (ảnh Day 11) | Xử lý trong v0 |
|---|---|
| Vạch đôi (A01, A04, A09, A11): Day 11 vẽ 2 polyline theo mentor | Nhóm chọn **1 polyline** giữa hai nét, `kind=double` (thuộc tính kind của Road v1.0); muốn đổi thì gửi CR. Vạch một liền một đứt (QCVN 1.4): ghi edge case |
| A05: đường không có vạch sơn | Không vẽ `lane`, không tính là thiếu; vẫn gán `drivable` |
| A06: vạch mép mòn, không thấy khoảng đứt đều | `style=solid` (chỉ khi không thấy khoảng đứt nào) |
| A07: vạch mờ sát chân dải phân cách | Chỉ vẽ đoạn thấy vệt sơn, không vẽ theo chân dải bê tông |
| B06: vệt giống vạch (ray tàu, vết sửa đường) | Không chắc là sơn: không gán, ghi edge case |
| B02: mặt sau cụm đèn từng bị gán nhầm là biển (QC1-10) · đèn đi bộ sáng xanh · cụm không sáng | `traffic_light, facing=back, color=unknown` · `type=pedestrian, color=green` · `color=off` |
| Biển phụ · hình biển in trên thùng xe/phản chiếu | Box riêng `supplementary` · không gán |
| A09: vạch chéo sát lề phải · làn bên cạnh có xe chạy về phía camera | Dải đỗ/vùng cấm: không gán `drivable` · làn ngược chiều: không gán `drivable` |

## 4. Ca chưa rõ → ghi `edge_cases.csv` (clip, khoảng frame, track ID, cách gán tạm, lý do), chờ triage

Vạch mờ gần mất · xe máy trên vỉa hè/lấn làn ngược chiều · đèn nhiều màu cùng sáng · mặt sau biển (tạm gán `facing=back, group=other`) · nhiều biển chung một cột, biển dán chồng · biển LED, bảng quảng cáo giống biển · C09 ban đêm. **Overlay/logo/phụ đề của video: không gán nhãn nào; nhãn bên dưới vẽ như không bị che.** `[CR-G03-04]` (clip07 camera đứng yên: xem quy tắc drivable `[CR-G03-01]`.) Gán theo quy tắc đã chốt; chưa có quy tắc thì gán tạm và ghi lý do. Round 1 không bàn overlap clip với nhau.
