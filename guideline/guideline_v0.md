# Guideline Road video v0 · Nhóm Day 20

| Mục | Nội dung |
|---|---|
| Phiên bản | v0, 2026-12-04. Danh sách lớp theo Road v2.0; quy tắc vẽ theo Road v1.0 (Day 11) |
| Người giữ | Khánh. Từ sau khi chốt v0, mọi thay đổi đi qua form CR-…, coach duyệt, ghi `changelog.md` → v1 |
| Dữ liệu | Clip dashcam nhóm tự thu thập (`slides/CREDITS.md`) · 5 fps (An cắt) · độ phân giải [điền sau] · CVAT track mode, frame step 1 |
| Phạm vi | Chỉ 4 lớp dưới đây. Không gán xe, người và các lớp Road khác |

## 1. Lớp, đơn vị track, thuộc tính

| Lớp | Vẽ gì · một track là gì | Thuộc tính (★ = đổi được theo frame) | Lý do chọn |
|---|---|---|---|
| `lane` | Polyline trên tâm vệt sơn, gần → xa. Một track = một vạch sơn; vạch đứt là một polyline; vạch đôi là một polyline giữa hai nét (`kind=double`) | position★ L1/R1/L2/R2/other · style★ solid/dashed · color white/yellow/other · kind single/double | Có trong [điền sau] frame |
| `road_curb` | Polyline theo chân bó vỉa nhìn thấy. Một track = một đoạn bó vỉa liên tục. Vạch sơn mép đường là `lane` | không | Có trong [điền sau] frame; nhiều đoạn đường không vạch |
| `drivable` | Polygon "đi được nếu đường trống". **Mỗi cảnh có đúng 1 track `direct`** và tối đa 1 track `alternative` cho mỗi làn cùng chiều bên cạnh | area_type direct/alternative | Có trong [điền sau] frame |
| `traffic_light` | Box sát vỏ cụm đèn cao ≥ 8 px, không gồm cần treo và bộ đếm ngược. Một track = một cụm | color★ red/yellow/green/off/unknown · type vehicle/pedestrian/beacon · facing front/side/back | [điền sau] cụm đèn; lớp có thuộc tính đổi theo thời gian |

Định nghĩa:

- **position:** L1/R1 là hai vạch sát hai bên làn xe đang đi, L2/R2 là vạch kế tiếp ra ngoài. Khi chuyển làn, đổi position ở **frame đầu tiên vạch nằm hẳn sang nửa kia của tâm đáy ảnh**.
- **direct** = làn đang đi, nối liền phía trước xe; **alternative** = làn cùng chiều kề bên. Không gồm vỉa hè, lề, dải đỗ sát lề, làn ngược chiều, thân xe mình. Không khoét lỗ quanh xe khác hay quanh chữ/logo chèn trên video.
- **color:** màu của đèn tròn chính đang sáng; chỉ có mũi tên sáng thì lấy màu mũi tên. `off` = thấy rõ mặt đèn và không đèn nào sáng; `unknown` = không thấy mặt đèn (nhìn ngang/sau, bị che, chói). **facing** lấy ở frame đầu tiên thấy rõ cụm đèn, giữ nguyên cả track.

Lớp không chọn (crosswalk, traffic_sign, stop_line, road_arrow, road_text): số frame xuất hiện [điền sau].

## 2. Năm quy tắc video (N = 10 frame, tức 2 s ở 5 fps)

1. **ID ổn định.** Một vật thật = một ID trong một cảnh. `lane` giữ ID theo vạch sơn, không theo position. `drivable` không tách/gộp track khi xe che mặt đường.
2. **Bị che.** Che một phần, hoặc che hoàn toàn **≤ N frame liên tiếp**: giữ ID, bật `occluded` trên đúng các frame bị che, tắt ở frame thấy lại. Che hoàn toàn **> N frame**: đặt `outside` ở frame đầu tiên mất hẳn, thấy lại thì mở ID mới. Ví dụ: thấy cuối f10, khuất f11–f20, thấy lại f21 → 10 frame, giữ ID; khuất f11–f21 → 11 frame, ID mới.
3. **Kết thúc track.** `outside` ở frame đầu tiên vật ra khỏi ảnh hoặc nhỏ dưới ngưỡng vì ở xa (đèn < 8 px cao; lane/curb < 20 px dài). Cắt cảnh: kết thúc **mọi** track ở frame đầu của cảnh mới, không nội suy qua chỗ cắt.
4. **Bắt đầu track.** Ở frame đầu tiên vật đạt ngưỡng; sau cắt cảnh; sau lần che > N. Không mở ID mới khi vật chỉ di chuyển, đổi hình hoặc đổi style.
5. **Thuộc tính ★ theo thời gian.** Đổi giá trị **tại đúng frame trạng thái thật đổi**, mỗi lần đổi thật là một lần sửa; không gán lại từng frame (flicker, QCV-22). Đèn nhấp nháy do camera mà frame trước và sau cùng màu: giữ màu đó. Thuộc tính không có ★ cố định cả track.

## 3. Cách làm trong CVAT

Sửa pre-label, không vẽ lại: đặt keyframe khoảng 5 frame một lần và thêm keyframe ở chỗ vật đổi hướng, bị che, vào/ra ảnh hoặc đổi thuộc tính. Xem lại **mọi frame**, kể cả frame nội suy; giữ thứ tự đỉnh polyline gần → xa để hình không giật. Lệch tâm vạch ≤ 5 px.

## 4. Ca khó đã gặp ở Day 11 (Road v1.0) → xử lý trong v0

| Ca (ảnh Day 11) | Xử lý trong v0 |
|---|---|
| Vạch đôi (A01, A04, A09, A11): Day 11 vẽ 2 polyline theo mentor, lint báo QC1-05 | **1 polyline** giữa hai nét, `kind=double`. Vạch một liền một đứt (QCVN 1.4): ghi edge case |
| Đường không có vạch sơn (A05) | Không vẽ `lane`, không tính là thiếu; vẽ `road_curb` nếu có bó vỉa |
| Vạch mép mòn đoạn giữa, không thấy khoảng đứt đều (A06) | `style=solid` |
| Vạch mờ sát chân dải phân cách (A07) | Chỉ vẽ `lane` ở đoạn thấy vệt sơn; không bám chân dải bê tông thay cho vạch |
| Vệt giống vạch: ray tàu, vết sửa đường (B06) | Không chắc là sơn: không gán, ghi edge case |
| Đèn (B02): mặt sau cụm đèn bị nhầm là biển · đèn người đi bộ sáng xanh · cụm không sáng | `facing=back, color=unknown` · `type=pedestrian, color=green` · `color=off` (thấy rõ mặt đèn) |
| Vạch chéo sát lề phải (A09) | Dải đỗ hoặc vùng cấm: không tính vào `direct` |
| Xe trong làn bên cạnh chạy về phía camera (A09) | Làn ngược chiều: không gán `drivable` |

## 5. Ca chưa rõ → ghi `edge_cases.csv`, xử lý theo quy tắc gần nhất, chờ triage

Vạch mờ gần mất · mép đất/cỏ không bó vỉa · xe máy trên vỉa hè/lấn làn ngược chiều · đèn nhiều màu cùng sáng · chữ/logo che phần lớn mặt đường · không rõ frame đổi position. Ghi: clip, frame, lớp/track ID, mô tả, quy tắc hiện hành, cách đã gán, đề xuất. Round 1 không bàn overlap clip với nhau.
