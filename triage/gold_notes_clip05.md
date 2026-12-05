# gold_notes — team-gold clip05_N4 (T6b)

Người chốt: An (Reviewer, Round 2). File gold: `cvat_export/team_clip05_N4_gold.xml` (19 track: 1 drivable, 3 lane, 4 đèn, 11 biển). Đầu vào: `team_clip05_N4_R2_Khanh.xml`, `team_clip05_N4_R2_Quan.xml`, guideline v1 (nháp, 5 CR còn "chờ coach"). Nền của gold là bản R2 Khánh; mỗi chỗ lệch chốt theo v1 sau khi xem frame, không theo bản của ai. Bản R2 Khánh sửa từ bài An, nên các dòng đổi so với bản gốc của An ghi rõ ở cột "Nguồn".

**So sánh hai bản R2** (`iaa_video.py`, bản R2 chính thức của Quân sau khi vẽ lại `direct`, commit f49c7eb): F1 **0,740**; drivable **1,000**; lane 0,220; đèn 0,842; biển 0,776; κ group 0,428; κ color 0,827. Các mốc cũ của cặp này: 0,532 (R2 Quân có `alternative`), 0,567, 0,599 (sau khi gỡ `alternative`, `direct` Quân còn hẹp).

## Quyết định từng chỗ lệch

| # | Track · frame | Chốt | Quy tắc v1 | Nguồn / bằng chứng |
|---|---|---|---|---|
| 1 | drivable, f0–49 | 1 `direct` duy nhất, bỏ cả hai `alternative` (bản R2 đầu: Khánh trái, Quân phải; cả hai đã gỡ ở bản R2 hiện tại). Quân ban đầu dùng `direct` hẹp một làn (IoU với bản Khánh 0,36); bản chính thức đã vẽ lại phủ toàn phần đường (drivable F1 giữa hai bản R2 = 1,000) | CR-G03-01: `direct` = toàn phần đường cùng chiều; giao lộ không vạch (f0–24) không có `alternative`; `alternative` chỉ khi có vạch làn liền, mà R1/R2 ở f25–49 là vạch đứt; vùng bên trái dải phân cách là làn ngược chiều | Hình `direct` lấy từ bản Khánh, bao lồi để lấp chỗ khuyết quanh xe (taxi f36–49; xe máy f0): v1 "phủ cả phần bị xe che, không khoét lỗ" |
| 2 | lane R1 (vạch đứt trắng), f25–49 | Dùng polyline của Quân (dài tới đáy ảnh); bỏ bản An/Khánh (dừng ngắn, lệch 9,7 px) | CR-G03-02: vẽ tâm vệt sơn; `dashed` khi thấy ≥ 2 vệt | Zoom f34, f44: các vệt sơn nằm trên đường của Quân; đường của An dừng cách vệt xa nhất ~27 px |
| 3 | lane R2 (vạch đứt trắng), f25–49 | Dùng polyline của Quân. Bản An/Khánh chỉ vẽ f26–34 và lệch 35,6 px | CR-G03-02 | Zoom f44: vệt sơn bên phải nằm trên đường của Quân |
| 4 | lane L1 (vạch vàng liền bên trái), f24–32 | Dùng hình của Quân, nhưng `color=yellow` (Quân gán `white`); kết thúc `outside` ở f33 | CR-G03-02: `color` theo màu quan sát | Zoom f24–30: vệt vàng rõ; f33 vạch biến mất sau bồn cây |
| 5 | đèn #1 (cụm trái), f14–20 | `color=off` f14–20, còn lại `green` (Quân: off từ f15; An: không đổi) | v1 §2 quy tắc 5: đổi ≥ 3 frame là đổi thật | Zoom f13 (mũi tên xanh sáng) và f14–16 (mặt đèn tối, bộ đếm vẫn sáng) |
| 6 | đèn #2 (cụm phải), f14–19 | `color=off` f14–19, còn lại `green` (Quân: off từ f15; An: off f17–19) | như dòng 5 | Zoom f13 (đèn tròn xanh sáng) và f14 (tối) |
| 7 | đèn mặt sau, f31–35 và f32–35 | Cả hai `facing=back`, `color=unknown`. Khánh ghi cụm thứ hai là `side`; Quân chỉ có một track | CR-G03-03: mặt sau cụm đèn luôn `back` + `unknown`; CR-G03-05: `occluded` vẫn hợp lệ | Zoom f31–35: thấy chụp che đèn phía sau, không thấy thấu kính |
| 8 | biển #5 (cột trái f0–35) | `group=prohibitory` (Khánh: warning) | CR-G03-03: tròn viền đỏ = cấm | Hình: biển tròn đỏ nền trắng |
| 9 | biển f35–49 (cột trái) | `group=prohibitory` (Khánh: warning) | CR-G03-03 | Quân gán prohibitory, khớp hình |
| 10 | biển f35–49 (tròn xanh dưới biển cấm) | `group=mandatory` (Khánh: other) | CR-G03-03: hiệu lệnh = tròn nền xanh | Quân gán mandatory |
| 11 | biển mặt sau f40–45 | Thêm track của Quân (`other` + `back`) | CR-G03-03: mặt sau biển luôn `other`/`back` | Zoom f40–45: mặt sau xám tròn trên cột sọc |
| 12 | Quân: hai track `other`/`back` f0–25 (nhận nhầm) | Bỏ (không thay bằng 3 biển ở dòng 14, đó là cột khác ở f29–38) | v1 §2 quy tắc 3: vật < 8 px ở xa không vẽ | Hai biển nhỏ ở f0–10 là mặt trước (9×8 px); tới f25 box trượt lên cửa sổ xe buýt |
| 14 | Thêm 3 biển trên cột nhỏ (An vẽ tay trong CVAT): 2 biển tròn viền đỏ f29–38 và f30–38 (`prohibitory`, `front`) và 1 biển phụ bên dưới (`supplementary`, `front`, bắt đầu f32) | CR-G03-03; v1 §1: một tấm một track, biển phụ có box riêng; v1 §2 quy tắc 4: bắt đầu khi biển cao ≥ 8 px | Biển phụ cao 7,3 px ở f30–31 (QCV-21 major) nên bắt đầu từ f32 (9,1 px); f33 đổi từ `outside` sang `occluded` (box nội suy giữa f32 và f34) vì chỉ bị che |
| 15 | Đèn mặt sau: kéo dài sớm hơn, f25–35 (track 1) và f29–35 (track 2), `occluded` ở các frame bị biển che | CR-G03-05: `occluded` suốt đời vẫn hợp lệ | An chỉnh trong CVAT |
| 13 | Quân: track `other`/`back` chỉ ở f45 | Bỏ | một frame; trùng với biển xanh đã có | Zoom f45: đĩa xanh là biển hiệu lệnh đã vẽ |

## Chỉ số của từng bản so với gold (`iaa_video.py`, cùng cấu hình v0)

| Bản | F1 tổng | drivable | lane | đèn | biển |
|---|---|---|---|---|---|
| An R1 | 0,620 | 1,000 | 0,260 | 0,348 | 0,706 |
| Loan R1 | 0,772 | 1,000 | 0,221 | 0,819 | 0,896 |
| Khánh R1 | 0,578 | 0,709 | 0,301 | 0,683 | 0,591 |
| Quân R1 | 0,443 | 0,000 | 0,109 | 0,750 | 0,623 |
| **Khánh R2** | **0,835** | 1,000 | 0,260 | 0,930 | 0,913 |
| **Quân R2** | **0,810** | 1,000 | 0,949 | 0,780 | 0,737 |

Kiểm tra: `check_tracks.py` cho gold 0 major, 191 review; `check_guideline_v0.py` LOI=0, CAN-XEM=18.

## Rủi ro và điểm cần xác nhận

- **v1 còn là bản nháp:** nếu coach từ chối CR-G03-01, dòng 1 đổi (drivable có thể giữ `alternative`); nếu từ chối CR-G03-03, dòng 5–10 hoàn lại quy tắc v0.
- **Dòng 1 dựa vào cách đọc "vạch làn liền":** R1/R2 ở f25–49 là vạch đứt nên không có `alternative`. Nếu nhóm đọc "vạch làn liền" là "vạch làn nhìn thấy", cần thêm `alternative` bên phải (như bản Quân). Nên ghi thành ca B để hỏi coach.
- **Hình drivable** là bao lồi của bản Khánh, chưa tinh chỉnh tay ở đường biên bên trái (f0): vùng giao lộ bên trái bị loại.
- **Box đèn** lấy từ bản Khánh (cụm đèn); box của An vẽ chỉ phần sáng nên điểm đèn của An so với gold chỉ 0,348.
- **An chốt gold sau khi làm bài gốc:** các dòng thay đổi so với bài An là 2, 3, 5, 6, 7 (An R1: lane lệch, đèn gán `side`).
