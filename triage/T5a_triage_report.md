# Báo cáo Triage T5a — clip05_N4 (4 annotator độc lập)

Người lập: Loan. Hạn gửi tối thiểu 3 form: 22:30.

## Nguồn và giới hạn
- 4 XML clip05 trên origin/main (d1ca966): Loan (bản v4, SHA-256 `304ce209…`, chính là bản dùng để tính IAA), An v2, Quân v2, Khánh; pre-label dùng để đối chiếu. IAA v0 tính lại 21:35 (`iaa_report.md`).
- Track ID trong báo cáo là ID **trong XML** của từng người (không phải ID CVAT và không so khớp theo số): các vật được ghép theo hình học (IoU/độ lệch polyline) và xem trên ảnh.
- Khai báo AI trong iaa_report: bản của Khánh do AI (Claude) sửa theo yêu cầu Khánh. Vì vậy các ca lỗi riêng của bản Khánh xếp loại A và không dẫn tới CR.
- Ảnh bằng chứng ở `evidence/`: ảnh toàn khung ở tỉ lệ nhỏ nhưng vẫn nên làm mờ biển số xe/mặt người trước khi nộp Google Form (chưa làm mờ).
- Chưa đọc được `guideline/cr_drafts.md`: file này không có trên origin/main (d1ca966) hay trong Downloads. Câu chữ đề xuất ở form là của Loan, cần so với bản nháp của Khánh khi có.
- Không tạo mã CR. Cột form_id để trống; tên F1–F5 chỉ là nhãn nội bộ.

## Tóm tắt (10 ca, từ 3 nhóm đồng thuận thấp nhất)
| Ca | Nhóm IAA | Lớp | Frame | Loại | Form |
|---|---|---|---|---|---|
| T5a-01 | drivable | drivable | 0-49 (đo f0,12,25,40,49) | **B** | F1 → CR-G03-01 |
| T5a-02 | lane | lane | 16-42 (An chỉ 26-33) | **B** | F2 (không có CR tương ứng) |
| T5a-03 | lane | lane | 18-49 | **B** | F2 → CR-G03-02 |
| T5a-04 | lane | lane | 18-49 | **C** | F2 → CR-G03-02 |
| T5a-05 | thuộc tính biển/đèn | traffic_light | 14-20 (light 3) và 14-19 (light 9) | **B** | F3 → CR-G03-03 |
| T5a-06 | thuộc tính biển/đèn | traffic_light | 0-13 và 21-26 (light 3) | **A** | — |
| T5a-07 | thuộc tính biển/đèn | traffic_sign | 0-45 | **A** | — |
| T5a-08 | thuộc tính biển/đèn | traffic_sign | 0-35 | **B** | F4 → CR-G03-03 |
| T5a-09 | thuộc tính biển/đèn | traffic_sign | 0-9 (Khánh 0-12) | **B** | F4 → CR-G03-03 |
| T5a-10 | thuộc tính biển/đèn | traffic_light | 31-35 (Loan 14: 32-35, 15: 33-35) | **B** | F5 → CR-G03-05 |

Phân bố: A = 2 (T5a-06, 07), B = 6 (01, 02, 03, 05, 08, 09), C = 2 (04, 10), D = 0. Không có ca D: không thấy chữ in/chói/kính bẩn/frame trùng gây bất đồng trong các ca trên (chưa quét toàn bộ để tìm D).

**Thống kê: A 2 · B 7 · C 1 · D 0 · tổng 10.** T5a-10 đổi C→B theo xác nhận của Khánh (track 14, 15 giữ nguyên; QCV-21 là cảnh báo sai; quy tắc thêm vào guideline v1 [CR-G03-05], chưa đối chiếu văn bản). Mã CR-G03-03/05 là do Khánh báo.

**form_id theo mã CR chính thức (changelog/Sheet lớp):** T5a-01→CR-G03-01; T5a-03, T5a-04→CR-G03-02; T5a-05, T5a-08, T5a-09→CR-G03-03; T5a-10→CR-G03-05. T5a-02 (màu vạch lane), T5a-06, T5a-07 (loại A) không có CR tương ứng nên để trống. T5a-05 chỉ liên quan một phần (CR-G03-03 nói ngưỡng bóng sáng ≥3 px, không nói đèn tối khi còn đếm ngược).

## T5a-01 — drivable — loại B
- **Clip / frame (CVAT index):** clip05_N4, 0-49 (đo f0,12,25,40,49)
- **Track theo từng người (ID trong XML):** Loan D0 direct; An D0 direct; Quân D0 direct + D20 alternative; Khánh D15 direct + D16 alternative
- **Khác biệt cụ thể:** Giao lộ rộng, không có vạch làn. Loan và An vẽ 1 direct phủ toàn bộ mặt đường (IoU Loan–An 0,62–0,97). Khánh vẽ direct rộng tương tự (IoU với Loan 0,70–0,78) + 1 alternative bên TRÁI (x≈1–528, vắng ở f40). Quân vẽ direct HẸP ở giữa (x≈288–956, diện tích khoảng 1/3 của Loan) + 1 alternative bên PHẢI (x≈708–1280); IoU của Quân với mọi bản khác chỉ 0,17–0,47, và alternative Quân vs alternative Khánh = 0.
- **Cách gán:** Loan: 1 direct toàn đường · An: 1 direct (đa giác 7 đỉnh) · Quân: direct hẹp + alternative phải · Khánh: direct rộng + alternative trái
- **Quy tắc hiện hành:** v0 §1: "1 track direct (làn đang đi) và tối đa 1 track alternative mỗi bên trái/phải (làn cùng chiều kề bên)"; "hình direct đi theo làn xe đang đi"; §3 A05: đường không vạch vẫn gán drivable.
- **Phân loại và lý do:** B — Quy tắc chỉ nói "làn đang đi" và "làn cùng chiều kề bên" nhưng không định nghĩa ranh giới direct khi không có vạch (giao lộ): đọc ra hai cách hợp lệ — direct = cả mặt đường cùng chiều, hoặc direct = bề rộng một làn quanh xe và phần còn lại là alternative. Cả bốn người đều bám chữ của quy tắc, không ai rõ ràng sai.
- **Liên quan pre-label:** Không: An và Loan giữ track drivable của pre-label (iaa_report §5), nên khớp 100% không phải do xem bài nhau; Quân vẽ lại khác pre-label (trùng 0,08).
- **Dòng IAA v0 liên quan:** IAA v0 mục 1: drivable F1 TB 0,40 (An–Loan 1,00; Khánh–Loan 0,71; Quân vs mọi người 0,00). Mục 4 điểm thấp #2.
- **Bằng chứng:** `evidence/c1_drivable_f25.png` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Form F1: nêu rõ cách xác định direct/alternative khi không có vạch hoặc dải phân cách nhìn thấy.

## T5a-02 — lane — loại B
- **Clip / frame (CVAT index):** clip05_N4, 16-42 (An chỉ 26-33)
- **Track theo từng người (ID trong XML):** Loan L4; An L5; Quân L1 (và L2); Khánh L13
- **Khác biệt cụ thể:** Cùng một vạch liền bên trái (cùng hình học: Loan vs Quân lệch 0,0 px, vs An 2,2 px). Loan và An gán color=yellow; Quân và Khánh gán white. Vạch trên ảnh f30 có màu vàng nhạt/be dưới nắng, bị mòn.
- **Cách gán:** Loan: yellow/solid/L1 · An: yellow/solid/L1 (f26-33) · Quân: white/solid L1→L2 · Khánh: white/solid/L1 (f0-32)
- **Quy tắc hiện hành:** v0 §1 lane: "color white/yellow/other"; không có quy tắc xác định màu khi vạch mòn hoặc dưới nắng vàng.
- **Phân loại và lý do:** B — Quy tắc liệt kê giá trị nhưng không nói cách quyết định khi màu vạch ngả vàng do ánh sáng/độ mòn; hai cách đọc: theo màu quan sát được (yellow) hoặc theo màu sơn mặc định của loại vạch (white). Pre-label gán white nên Quân/Khánh có thể chỉ giữ pre-label (cần hỏi họ) — chưa kết luận ai sai.
- **Liên quan pre-label:** Có thể: pre-label lane 22 = white/solid; Loan và An đã sửa sang yellow, Quân và Khánh giữ white.
- **Dòng IAA v0 liên quan:** IAA v0 mục 1: lane F1 TB 0,30. Thuộc tính color của lane không có trong bảng kappa (chỉ có position/style).
- **Bằng chứng:** `evidence/c2_lane_color_f30.png` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Form F2 (một phần): quy tắc gán color lane khi màu không rõ.

## T5a-03 — lane — loại B
- **Clip / frame (CVAT index):** clip05_N4, 18-49
- **Track theo từng người (ID trong XML):** Loan L5 (R1) và L6 (R2); An L6 (R1) và L7 (R2); Khánh L12 (R1); Quân không có track tương ứng
- **Khác biệt cụ thể:** Vạch liền bên phải làn xe (mòn, nhìn thấy các vệt ngắn). Loan và An gán style=dashed (cùng hình học, lệch 1,2–4,4 px); Khánh gán solid cho R1 (L12, lệch 6,1 px so với Loan — gần ngưỡng 5 px); R2 (Loan L6 f18-35, An L7 f26-34): Khánh không vẽ track tương ứng.
- **Cách gán:** Loan/An: dashed · Khánh: solid · Quân: không vẽ
- **Quy tắc hiện hành:** v0 §1: "vạch đứt là một polyline"; §3 A06: "vạch mép mòn, không thấy khoảng đứt đều → style=solid (chỉ khi không thấy khoảng đứt nào)".
- **Phân loại và lý do:** B — A06 nói solid khi KHÔNG thấy khoảng đứt nào, nhưng không nói phải làm gì khi chỉ thấy khoảng đứt ở vài frame hoặc không đều: Khánh coi là mòn → solid, Loan/An thấy các khoảng trống → dashed. Position khá đồng thuận (κ 0,50 TB).
- **Liên quan pre-label:** Pre-label gán solid (lane 32/33); Loan và An sửa sang dashed, Khánh giữ solid.
- **Dòng IAA v0 liên quan:** IAA v0 mục 2: κ style Loan–Khánh 0,00, An–Khánh 0,00, TB 0,33; lane F1 TB 0,30 (Khánh–Loan 0,24; An–Khánh 0,24).
- **Bằng chứng:** `evidence/c3_lane_style_f36.png` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Form F2: điều kiện gán dashed/solid trên vạch mòn.

## T5a-04 — lane — loại C
- **Clip / frame (CVAT index):** clip05_N4, 18-49
- **Track theo từng người (ID trong XML):** Quân: không có track cho vạch phải (L5/L6 của Loan, L6/L7 của An, L12 của Khánh); Quân có L1, L2, L3, L6, L22
- **Khác biệt cụ thể:** Ba người (Loan, An, Khánh) đều vẽ vạch mòn bên phải, Quân không vẽ (không có polyline nào trong 12 px). Ở f44 (đã xem ảnh) vạch phải gần như không thấy (chỉ vài vệt ngắn trong bóng đổ). Quân có 5 track lane, vài track rất ngắn (L6: f48-49; L22: f45-49) và position đổi L1↔L2 ở L1/L2 (flicker proxy 13 với Loan).
- **Cách gán:** Quân: không gán · Loan/An/Khánh: gán
- **Quy tắc hiện hành:** v0 §1/§2: lane <20 px → outside; vạch mờ gần mất → ghi edge case (§4); "chỉ vẽ đoạn thấy vệt sơn".
- **Phân loại và lý do:** C — Vạch rất mờ, chỉ thấy vài vệt trên mặt đường mòn: "không gán" là kết quả chấp nhận được; tuy nhiên ba người gán nên có thể là A (Quân bỏ sót). Cần coach xác nhận; chọn C vì hình quá mờ chứ không có quy tắc nào buộc phải vẽ.
- **Liên quan pre-label:** Không rõ.
- **Dòng IAA v0 liên quan:** IAA v0 mục 4 #1: "Quân gán position khác cả 3 người (κ = 0 ở mọi cặp có Quân)"; lane Quân–Loan 0,37, An–Quân 0,14.
- **Bằng chứng:** `evidence/c3_lane_style_f36.png (f36; f44 chỉ để xem nội bộ vì có biển số)` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Gộp vào Form F2 (điều kiện vẽ lane).

## T5a-05 — traffic_light — loại B
- **Clip / frame (CVAT index):** clip05_N4, 14-20 (light 3) và 14-19 (light 9)
- **Track theo từng người (ID trong XML):** Loan light 3 và 9; An light 1 và 2; Quân light 8 và 9; Khánh light 7 và 8
- **Khác biệt cụ thể:** Đèn xe (type=vehicle, facing=front) trên cột ngang: từ f14 đến f19-20 mặt đèn tối hẳn trong khi bộ đếm ngược vẫn sáng (số 40). Đã xem ảnh f16 (light 3, light 9) và f18 (light 9): vỏ đèn thấy rõ, không lamp nào sáng. Light 3: Loan off f14-20; Quân green; An green; Khánh off cả f0-26. Light 9: Loan off f14-19; An off f17-19; Quân/Khánh green cả 24 frame.
- **Cách gán:** Light 3: Loan off f14-20 · An green · Quân green · Khánh off f0-26. Light 9: Loan off f14-19 · An off f17-19 · Quân green · Khánh green
- **Quy tắc hiện hành:** v0 §1: "off = thấy rõ mặt đèn, không đèn nào sáng; unknown = không xác định được"; §2 quy tắc 5: "Đổi ≥ 3 frame là đổi thật".
- **Phân loại và lý do:** B — Chữ quy tắc "off = thấy rõ mặt đèn, không đèn nào sáng" + "≥3 frame là đổi thật" ủng hộ off (Loan); chưa có đủ bằng chứng để nói Quân/Khánh sai vì họ có thể đã coi đoạn tối là nhiễu/nhấp nháy khi bộ đếm ngược vẫn sáng (chưa hỏi) hoặc giữ nhãn pre-label; quy tắc không nói gì về bộ đếm ngược và nguyên nhân tối. Nếu coach đọc chữ quy tắc là đủ thì ca này chuyển sang A cho Quân/Khánh. An (3 frame) và Loan (6-7 frame) khác nhau chỉ ở số frame coi là off. Pre-label gán off ở f16 (track pre 14/27) cho light 9.
- **Liên quan pre-label:** Có: pre-label off ở f16 cho light 9 (IoU 1,00 track pre 14 và 27); light 3 không có track pre khớp.
- **Dòng IAA v0 liên quan:** IAA v0 mục 2: κ color đèn TB 0,48 (Loan–An 0,98 nhưng Quân–Loan 0,29, Khánh–Loan 0,31); mục 3: flicker proxy Quân–Loan 13, An–Quân 11.
- **Bằng chứng:** `evidence/c5_light_f10_16_23.png` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Form F3: định nghĩa off, quan hệ với bộ đếm ngược, số frame.

## T5a-06 — traffic_light — loại A
- **Clip / frame (CVAT index):** clip05_N4, 0-13 và 21-26 (light 3)
- **Track theo từng người (ID trong XML):** Khánh light 7 (color=off cả f0-26) vs Loan 3, An 1, Quân 8 (green)
- **Khác biệt cụ thể:** Ở f10 và f24 (đã xem ảnh) mũi tên xanh trên đèn bên trái SÁNG rõ ràng, Khánh vẫn gán off cho cả đoạn f0-26 (27 frame). Ba người còn lại gán green ngoài khoảng f14-20 (chỉ f10 và f24 xem từng ảnh; các frame khác suy từ nhãn của ba người). Thêm: box của An cho light 1 (34 px rộng) và light 2 (48 px rộng) gồm cả bộ đếm ngược, trong khi box của Loan/Quân cho cùng đèn rộng khoảng 14-20 px.
- **Cách gán:** Khánh: off · Loan/An/Quân: green
- **Quy tắc hiện hành:** v0 §1: "color: màu đèn tròn chính đang sáng; chỉ có mũi tên sáng thì lấy màu mũi tên"; "Box sát vỏ cụm đèn… không gồm … bộ đếm ngược".
- **Phân loại và lý do:** A — Quy tắc rõ: chỉ mũi tên sáng thì lấy màu mũi tên (green); Khánh gán off sai ở f10 và f24 (đã xem ảnh); các frame còn lại của f0-26 chưa xem từng frame nhưng cùng một track nên khả năng cao cùng lỗi. Bản clip05 của Khánh do AI sửa (theo khai báo trong iaa_report) nên ghi nhận là lỗi của một bản, không đưa thành CR. Box rộng của An là lỗi A thứ hai (rule loại bộ đếm).
- **Liên quan pre-label:** Không: pre-label không có track khớp light 3.
- **Dòng IAA v0 liên quan:** IAA v0 mục 2: κ color Khánh–Loan 0,31; An–Khánh 0,61.
- **Bằng chứng:** `evidence/c5_light_f10_16_23.png (hàng đầu f10)` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Không làm form (loại A → sẽ bị Reject). Ghi chú nhắc trong Form F3 ví dụ sai.

## T5a-07 — traffic_sign — loại A
- **Clip / frame (CVAT index):** clip05_N4, 0-45
- **Track theo từng người (ID trong XML):** Loan sign 10 và 2; An 13 và 4; Quân 11 (và 17 từ f34); Khánh 0 và 6
- **Khác biệt cụ thể:** Biển cấm đi ngược chiều (tròn đỏ gạch ngang) trên cột trái f0-35 và biển tròn viền đỏ có ký hiệu (cột phải, f0-45): Loan và An gán prohibitory (Quân gán prohibitory cho biển cột trái); Khánh gán warning cho cả hai. Ở f10 và f28 (đã xem ảnh) Quân không có box cho biển cột phải; track Quân 17 chỉ bắt đầu từ f34.
- **Cách gán:** Khánh: warning · Loan/An/Quân: prohibitory · Quân: không có box biển cột phải ở f10 và f28
- **Quy tắc hiện hành:** v0 §1 group: "cấm = prohibitory … nguy hiểm và cảnh báo = warning … Chưa đủ bằng chứng = other, không đoán".
- **Phân loại và lý do:** A — Hình tròn viền đỏ là biển cấm theo QCVN 41 (không phải cảnh báo hình tam giác); quy tắc rõ. Khánh (bản AI sửa) gán warning sai ở 2 biển; Quân không có box cho biển cột phải ở f10 và f28 (đã xem); chưa xác minh f0-9, f11-27, f29-33. Không đủ bằng chứng để kết luận Quân sai, chỉ ghi nhận khác biệt.
- **Liên quan pre-label:** Không: pre-label gán toàn bộ group=other (track pre 30/7/8); Loan và An đã sửa sang prohibitory.
- **Dòng IAA v0 liên quan:** IAA v0 mục 2: κ group Khánh–Loan −0,09; An–Khánh 0,00; mục 4 #3.
- **Bằng chứng:** `evidence/c6_signs_pole_f10.png` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Không làm form (loại A).

## T5a-08 — traffic_sign — loại B
- **Clip / frame (CVAT index):** clip05_N4, 0-35
- **Track theo từng người (ID trong XML):** Loan sign 11; An 14; Quân 10; Khánh: không có box
- **Khác biệt cụ thể:** Biển tròn nền xanh có vạch chéo trắng đặt ngay dưới biển cấm đi ngược chiều, cùng cột. Loan và An gán mandatory (hiệu lệnh); Quân gán supplementary (biển phụ); Khánh không vẽ biển này.
- **Cách gán:** Loan/An: mandatory · Quân: supplementary · Khánh: không gán
- **Quy tắc hiện hành:** v0 §1 group: "hiệu lệnh = mandatory … biển phụ = supplementary"; §3: "Biển phụ … Box riêng supplementary"; §4: "nhiều biển chung một cột, biển dán chồng" → ghi edge case.
- **Phân loại và lý do:** B — Quy tắc không định nghĩa "biển phụ" bằng hình dạng/vị trí; một biển tròn có hình nằm dưới biển chính có thể bị đọc là biển phụ. §4 liệt kê "nhiều biển chung một cột" là ca chưa rõ nhưng chưa nói cách gán.
- **Liên quan pre-label:** Có thể: pre-label gán other (track pre 7), Loan/An sửa sang mandatory, Quân sang supplementary.
- **Dòng IAA v0 liên quan:** IAA v0 mục 2: κ group TB 0,29; κ Quân–Loan 0,40.
- **Bằng chứng:** `evidence/c6_signs_pole_f10.png` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Form F4: cách phân biệt biển phụ với biển hiệu lệnh khi hai biển chồng trên một cột.

## T5a-09 — traffic_sign — loại B
- **Clip / frame (CVAT index):** clip05_N4, 0-9 (Khánh 0-12)
- **Track theo từng người (ID trong XML):** Loan sign 1; An 3; Quân 7; Khánh 1
- **Khác biệt cụ thể:** Biển chữ nhật nền xanh, hai dòng chữ trắng (không đọc được ở độ phân giải này) gắn trên cột sọc đỏ-trắng ở mép phải ảnh (≈x1086-1112, y396-413 ở f0). Box khớp (An–Loan 1,00; IoU Quân/Khánh 0,62-0,63). Loan và An gán information; Quân và Khánh gán other.
- **Cách gán:** Loan/An: information · Quân/Khánh: other
- **Quy tắc hiện hành:** v0 §1 group: "chỉ dẫn = information … Chưa đủ bằng chứng = other, không đoán".
- **Phân loại và lý do:** B — Cả hai cách đọc đều đúng chữ quy tắc: biển chữ nhật xanh = chỉ dẫn (information) hoặc chưa đủ bằng chứng nên other. Quy tắc không nói gì về biển tên đường/biển dẫn hướng chỉ có chữ và không nói chữ phải đọc được hay không. Cùng câu hỏi như ca biển tên đường ở clip06 của Loan (edge case T3c).
- **Liên quan pre-label:** Có: pre-label gán other (track pre 6 và 12); Loan và An sửa sang information.
- **Dòng IAA v0 liên quan:** IAA v0 mục 2: κ group TB 0,29 (An–Loan 0,96 vì cùng chọn information; Quân–Loan 0,40).
- **Bằng chứng:** `evidence/c9_sign1_f1.png` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Form F4: gán group cho biển chữ nhật xanh chỉ có chữ (information/other).

## T5a-10 — traffic_light — loại B
- **Clip / frame (CVAT index):** clip05_N4, 31-35 (Loan 14: 32-35, 15: 33-35)
- **Track theo từng người (ID trong XML):** Loan light 14 và 15 (XML) ; An light 9 (back) và 10 (side); Quân/Khánh: không có
- **Khác biệt cụ thể:** Hai cụm đèn quay lưng/nghiêng nằm sau biển cấm và biển hiệu lệnh trên cột, chỉ lộ một phần sau hai biển (f33). Loan: 2 track facing=back, color=unknown, occluded cả đời. An: 2 track (back và side). Quân, Khánh: không gán.
- **Cách gán:** Loan: 2 track back/unknown/occluded · An: back + side · Quân/Khánh: không gán
- **Quy tắc hiện hành:** v0 §3 B02: "traffic_light, facing=back, color=unknown"; §2 quy tắc 2: che một phần → occluded; box ≥ 8 px.
- **Phân loại và lý do:** B — Quy tắc mơ hồ (hai cách đọc): B02 + §2 quy tắc 2 cho gán mặt sau và bật occluded khi bị che một phần, nhưng script team coi track toàn shape occluded là QCV-21 [major] "no visible shapes". Quyết định của Khánh (leader, báo qua tin nhắn cho Loan): giữ nguyên track 14, 15 vì là nhãn hợp lệ (bị che một phần, box >= 8 px); QCV-21 là cảnh báo sai của script; đã thêm quy tắc vào guideline v1 [CR-G03-05]. Mã và câu chữ CR chưa đối chiếu được với file guideline v1 (chưa có trên origin/main). Loại đổi C -> B theo xác nhận của Khánh.
- **Liên quan pre-label:** Có thể: pre-label có 16 track đèn; hai cụm này không có track khớp (chưa kiểm sâu).
- **Dòng IAA v0 liên quan:** IAA v0 mục 1: đèn F1 Loan–An 0,38 (khác nhau về số track đèn); iaa_report §6: Loan có 2 lỗi major track 14, 15 (Khánh xác nhận là cảnh báo sai của script).
- **Bằng chứng:** `evidence/c8_backlights_f33.png` (ảnh gốc + overlay bốn người)
- **Đề xuất hướng giải quyết:** Form F5 (CR-G03-05 do Khánh báo): track đèn quay lưng bị che một phần nhưng box >= 8 px; QCV-21 coi occluded là không nhìn thấy.
