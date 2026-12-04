# Guideline Road video v0 · Nhóm Day 20

| Mục | Nội dung |
|---|---|
| Phiên bản | v0 (2026-12-04), dựa trên Road v2.0, quy tắc vẽ lấy từ Road v1.0 (Day 11) |
| Người giữ guideline | Khánh. Mọi thay đổi đi qua form đề xuất CR-…, ghi vào `changelog.md` |
| Dữ liệu | Clip dashcam Việt Nam do nhóm tự thu thập (xem `slides/CREDITS.md`), CVAT chế độ track |
| Không gán | crosswalk, traffic_sign, stop_line, road_arrow, road_text; xe, người |

## 1. Bốn lớp cốt lõi và lý do

| Lớp | Hình | Thuộc tính | Lý do chọn |
|---|---|---|---|
| `lane` | polyline, tâm vệt sơn, gần → xa | position L1/R1/L2/R2/other · style solid/dashed · color white/yellow/other · kind single/double | Có trong __/__ frame; cần cho giữ làn |
| `road_curb` | polyline, mép đường không có vạch sơn | không | Có trong __/__ frame; đường Việt Nam nhiều đoạn không vạch, mép đường là ranh giới duy nhất |
| `drivable` | polygon, "đi được nếu đường trống" | area_type direct/alternative | Có trong __/__ frame; luôn có, kể cả hẻm không vạch |
| `traffic_light` | box sát vỏ cụm đèn | **color** red/yellow/green/off/unknown (đổi theo thời gian) · type vehicle/pedestrian/beacon · facing front/side/back | Có __ cụm đèn ở __ clip; là lớp duy nhất có thuộc tính đổi trong video |

Lớp không chọn: (điền số frame) crosswalk, traffic_sign, stop_line, road_arrow, road_text xuất hiện ít hơn hoặc ngoài phạm vi buổi.

## 2. Năm quy tắc cho video

1. **ID ổn định.** Một vật thật = một track từ lúc xuất hiện đến lúc mất hẳn. `lane` giữ ID theo *vạch sơn*, không theo vị trí: khi xe chuyển làn, vạch R1 cũ trở thành L1 nhưng vẫn cùng ID; `position` của vạch đó đổi tại frame xe đè qua vạch.
2. **Bị che.** Bị che ≤ **N = 10 frame** (2 s ở 5 fps) *[Khánh chốt N]*: giữ nguyên track, bật `occluded` trên các frame bị che, không tạo track mới. Che > N frame: kết thúc track (outside) và bắt đầu track mới khi thấy lại.
3. **Kết thúc track.** Đặt `outside` ở frame đầu tiên vật ra khỏi khung hình hoặc nhỏ hơn ngưỡng (đèn < 8 px chiều cao; vạch/mép còn thấy < 20 px chiều dài). Cắt cảnh trong clip (video tổng hợp): **mọi track kết thúc tại frame cắt**.
4. **Bắt đầu track mới.** Khi vật mới đi vào khung và đạt ngưỡng ở quy tắc 3; sau một lần che > N frame; sau cắt cảnh. Không mở track mới chỉ vì hình đổi dạng (vạch liền chuyển sang đứt: giữ track, ghi vào edge-case log).
5. **Thuộc tính đổi theo thời gian.** Chỉ `traffic_light.color` và `lane.position` được đổi giữa chừng. Đổi **đúng một lần tại frame đổi thật** (đèn bật màu mới), không gán lại từng frame (tránh flicker, QCV-22). Đèn chập chờn do camera: giữ màu cũ, ghi edge-case log.

Cách làm trong CVAT: sửa keyframe (cách 5 frame hoặc ở chỗ vật đổi hướng), để CVAT nội suy; không vẽ lại từ đầu trên pre-label.

## 3. Quy tắc vẽ (giữ từ Road v1.0)

- `lane`: tâm vệt sơn, lệch ≤ 5 px; vạch đứt là một polyline; dừng ở điểm xa nhất còn thấy vạch. Vạch mép ngoài 3.1 (trắng) là `lane`, không phải `road_curb`.
- `drivable`: không khoét lỗ quanh xe khác; không gồm vỉa hè, lề, dải đỗ sát lề, thân xe mình, logo/chữ chèn trên video.
- `traffic_light`: gán cụm cao ≥ 8 px; hộp sát vỏ, không gồm cần treo; đèn đếm ngược đi kèm không gán riêng.

## 4. Ca chưa rõ (đưa vào edge-case log khi gặp)

- Vạch mờ gần như mất: còn là `lane` không?
- Đường không có vỉa hè, mép là đất/cỏ: có gán `road_curb`?
- Vùng xe máy đi trên vỉa hè / lấn làn ngược chiều: có thuộc `drivable`?
- Đèn quay ngang (facing side) không thấy màu: `unknown` hay bỏ?
- Khung hình có watermark/khung chữ của kênh che mặt đường.
