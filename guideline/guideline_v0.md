# Guideline Road video v0 · Nhóm Day 20

| Mục | Nội dung |
|---|---|
| Phiên bản | v0, 2026-12-04. Danh sách lớp theo Road v2.0; quy tắc vẽ theo Road v1.0 (Day 11) |
| Người giữ | Khánh. Từ sau khi chốt v0, mọi thay đổi đi qua form CR-…, coach duyệt, ghi `changelog.md` → v1 |
| Dữ liệu | 7 clip chính + 2 dự phòng, dashcam Hà Nội / TP.HCM, CC BY (An thu thập, `slides/CREDITS.md`) · 10 s · 5 fps · rộng 1280 px · CVAT track mode |
| Phạm vi | Chỉ 4 lớp dưới đây. Không gán xe, người, road_curb, crosswalk, stop_line, road_arrow, road_text |

## 1. Lớp, đơn vị track, thuộc tính

| Lớp | Vẽ gì · một track là gì | Thuộc tính (★ = đổi được theo frame) | Lý do chọn (cảnh theo CREDITS) |
|---|---|---|---|
| `lane` | Polyline trên tâm vệt sơn, gần → xa. Một track = một vạch sơn; vạch đứt là một polyline; vạch đôi là một polyline giữa hai nét (`kind=double`) | position★ L1/R1/L2/R2/other · style★ solid/dashed · color white/yellow/other · kind single/double | Vạch rõ ở clip01, vạch đôi vàng clip02; [điền sau] frame |
| `drivable` | Polygon "đi được nếu đường trống". **Mỗi cảnh có đúng 1 track `direct`** và tối đa 1 track `alternative` cho mỗi làn cùng chiều bên cạnh | area_type direct/alternative | Có ở mọi clip, kể cả đoạn không vạch; [điền sau] frame |
| `traffic_light` | Box sát vỏ cụm đèn cao ≥ 8 px, không gồm cần treo và bộ đếm ngược. Một track = một cụm | color★ red/yellow/green/off/unknown · type vehicle/pedestrian/beacon · facing front/side/back | Đèn ở clip03, 05, 07, C08, C09; thuộc tính màu đổi theo thời gian |
| `traffic_sign` | Box sát mép tấm biển cao ≥ 8 px, không gồm cột. Một tấm = một track; biển phụ có box riêng | group prohibitory/mandatory/warning/information/supplementary/other · facing front/side/back | Nhiều biển ở clip04, 05, 06, 07, C08 (biển cấm, cảnh báo) |

Định nghĩa:

- **position:** L1/R1 là hai vạch sát hai bên làn xe đang đi, L2/R2 là vạch kế tiếp ra ngoài. Khi chuyển làn, đổi position ở **frame đầu tiên vạch nằm hẳn sang nửa kia của tâm đáy ảnh**.
- **direct** = làn đang đi, nối liền phía trước xe; **alternative** = làn cùng chiều kề bên. Không gồm vỉa hè, lề, dải đỗ sát lề, làn ngược chiều, thân xe mình. Không khoét lỗ quanh xe khác hay chữ/logo trên video.
- **color (đèn):** màu đèn tròn chính đang sáng; chỉ có mũi tên sáng thì lấy màu mũi tên. `off` = thấy rõ mặt đèn, không đèn nào sáng; `unknown` = không thấy mặt đèn (nhìn ngang/sau, bị che, chói).
- **group (biển):** theo chức năng QCVN 41: cấm = prohibitory, hiệu lệnh = mandatory, nguy hiểm và cảnh báo = warning, chỉ dẫn = information, biển phụ = supplementary; không xếp được = other.
- **facing** (đèn, biển) lấy ở frame đầu tiên thấy rõ, giữ nguyên cả track.

## 2. Năm quy tắc video (N = 10 frame, tức 2 s ở 5 fps)

1. **ID ổn định.** Một vật thật = một ID trong một cảnh. `lane` giữ ID theo vạch sơn, không theo position. `drivable` không tách/gộp track khi xe che mặt đường.
2. **Bị che.** Che một phần, hoặc che hoàn toàn **≤ N frame liên tiếp**: giữ ID, bật `occluded` trên đúng các frame bị che, tắt ở frame thấy lại. Che hoàn toàn **> N frame**: `outside` ở frame đầu tiên mất hẳn, thấy lại thì mở ID mới. Ví dụ: thấy cuối f10, khuất f11–f20, thấy lại f21 → 10 frame, giữ ID; khuất f11–f21 → 11 frame, ID mới.
3. **Kết thúc track.** `outside` ở frame đầu tiên vật ra khỏi ảnh hoặc nhỏ dưới ngưỡng vì ở xa (đèn, biển < 8 px cao; lane < 20 px dài). Cắt cảnh: kết thúc **mọi** track ở frame đầu của cảnh mới, không nội suy qua chỗ cắt.
4. **Bắt đầu track.** Ở frame đầu tiên vật đạt ngưỡng; sau cắt cảnh; sau lần che > N. Không mở ID mới khi vật chỉ di chuyển, đổi hình hoặc đổi style.
5. **Thuộc tính ★ theo thời gian.** Đổi giá trị **tại đúng frame trạng thái thật đổi**, mỗi lần đổi thật là một lần sửa; không gán lại từng frame (flicker, QCV-22). Đèn nhấp nháy do camera mà frame trước và sau cùng màu: giữ màu đó. Thuộc tính không có ★ cố định cả track (group biển không đổi khi biển đến gần).

**Cách làm trong CVAT:** sửa pre-label, không vẽ lại; keyframe khoảng 5 frame một lần và ở chỗ vật đổi hướng, bị che, vào/ra ảnh, đổi thuộc tính. Xem lại **mọi frame**, kể cả frame nội suy; giữ thứ tự đỉnh polyline gần → xa. Lệch tâm vạch ≤ 5 px.

## 3. Ca khó đã gặp ở Day 11 (Road v1.0) → xử lý trong v0

| Ca (ảnh Day 11) | Xử lý trong v0 |
|---|---|
| Vạch đôi (A01, A04, A09, A11): Day 11 vẽ 2 polyline theo mentor, lint báo QC1-05 | **1 polyline** giữa hai nét, `kind=double`. Vạch một liền một đứt (QCVN 1.4): ghi edge case |
| Đường không vạch (A05) · vạch mép mòn (A06) · vạch mờ sát chân dải phân cách (A07) | Không vẽ `lane`, vẫn gán `drivable` · `style=solid` · chỉ vẽ đoạn thấy vệt sơn |
| Vệt giống vạch: ray tàu, vết sửa đường (B06) | Không chắc là sơn: không gán, ghi edge case |
| Đèn (B02): mặt sau cụm đèn bị gán nhầm là biển (QC1-10) · đèn đi bộ sáng xanh · cụm không sáng | `traffic_light, facing=back, color=unknown` · `type=pedestrian, color=green` · `color=off` |
| Biển (Road v1.0): biển phụ · hình biển in trên thùng xe/phản chiếu · không chắc nhóm | Box riêng `supplementary` · không gán · nhóm gần nhất theo chức năng + ghi edge case |
| Vạch chéo sát lề phải (A09) · xe trong làn bên cạnh chạy về phía camera (A09) | Dải đỗ/vùng cấm: không tính vào `direct` · làn ngược chiều: không gán `drivable` |

## 4. Ca chưa rõ → ghi `edge_cases.csv`, xử lý theo quy tắc gần nhất, chờ triage

Vạch mờ gần mất · xe máy trên vỉa hè/lấn làn ngược chiều · đèn nhiều màu cùng sáng · mặt sau biển (chưa rõ có gán: tạm gán `facing=back, group=other`) · nhiều biển chung một cột hoặc biển dán chồng · biển điện tử/LED, bảng quảng cáo giống biển · clip07 camera đứng yên, C09 ban đêm · chữ/logo che mặt đường. Ghi đủ các cột của `edge_cases.csv`. Round 1 không bàn overlap clip với nhau.
