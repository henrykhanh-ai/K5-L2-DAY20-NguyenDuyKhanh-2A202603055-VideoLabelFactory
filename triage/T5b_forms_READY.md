# T5b — Nội dung form đề xuất sửa guideline (sẵn để sao chép vào Google Form)

Người đề xuất: Loan, nhóm G03. `cr_id`, `status`, `coach_note` để trống (coach/Form tự điền). Không có mã CR.

Thứ tự ưu tiên gửi: **F1, F2, F3** (đủ 3 form tối thiểu, bằng chứng mạnh nhất) → F4 → F5 (nháp). Ca loại A (T5a-06, T5a-07) không có form vì sẽ bị Reject. Mã CR-G03-03 và CR-G03-05 do Khánh báo bằng tin nhắn, chưa đối chiếu với guideline v1 (chưa có trên origin/main). Chưa gửi form nào, chưa có xác nhận coach.
Lưu ý: `guideline/cr_drafts.md` của Khánh không có trên origin/main nên chưa đối chiếu câu chữ; hãy so lại khi có file.
Ảnh bằng chứng nằm ở `T5_final/evidence/` — làm mờ biển số xe/mặt người trước khi đính kèm Google Form.

## F1 — Drivable: cách xác định direct/alternative khi không có vạch làn hoặc dải phân cách
- **cr_id:** (để trống)
- **team:** G03
- **proposer:** Loan
- **evidence:** clip05_N4 f0–f49 (đo f0, f12, f25, f40, f49); ảnh evidence/c1_drivable_f25.png. 4 bản độc lập: Loan 1 direct; An 1 direct; Quân 1 direct hẹp + 1 alternative phải; Khánh 1 direct + 1 alternative trái. IoU direct Loan–An 0,62–0,97; Quân vs mọi người 0,17–0,47. Ca T5a-01 (loại B).
- **current_rule:** v0 §1: "1 track direct (làn đang đi) và tối đa 1 track alternative mỗi bên trái/phải (làn cùng chiều kề bên)"; "hình direct đi theo làn xe đang đi"; §3 A05 (đường không vạch vẫn gán drivable).
- **problem:** Quy tắc không định nghĩa ranh giới của "làn đang đi" khi mặt đường không có vạch. Hai cách đọc hợp lệ: (1) direct = cả mặt đường cùng chiều phía trước, không gán alternative; (2) direct = bề rộng một làn quanh xe, phần cùng chiều còn lại là alternative. Kết quả: drivable F1 TB 0,40 (Quân vs 3 người = 0,00), mỗi người có số track khác nhau (1/1/2/2).
- **proposed_rule:** (a) Khi trong đoạn clip không thấy vạch làn hoặc dải phân cách ngăn làn cùng chiều: direct là một polygon phủ toàn bộ mặt đường cùng chiều phía trước xe; KHÔNG gán alternative; ghi edge case "đường không vạch". (b) Khi thấy vạch làn hoặc dải phân cách: direct nằm giữa hai ranh giới sát làn xe đang đi; phần mặt đường cùng chiều bên kia ranh giới là alternative (tối đa một track mỗi bên). (c) Không chia direct theo vị trí xe khác hay theo bề rộng ước lượng. Không đặt ngưỡng số mới.
- **impact:** Drivable: 6 track trong 4 bản clip05 (Loan 1, An 1, Quân 2, Khánh 2). Quy tắc (a) giữ nguyên bản Loan và An; Quân và Khánh phải bỏ alternative; Quân phải mở rộng direct. QC: chỉ số area_type chỉ tính khi có alternative hợp lệ.
- **Ví dụ áp dụng đúng/sai:** Đúng: f25 clip05 — giao lộ rộng không vạch, 1 direct phủ toàn mặt đường cùng chiều (bản Loan/An). Sai: direct hẹp ở giữa kèm alternative bên phải khi không có vạch hay dải phân cách (bản Quân).
- **status / coach_note:** (để trống)

## F2 — Lane: gán color, style (dashed/solid) và điều kiện vẽ trên vạch mòn
- **cr_id:** (để trống)
- **team:** G03
- **proposer:** Loan
- **evidence:** clip05_N4 f16–f49; ảnh evidence/c2_lane_color_f30.png (color) và evidence/c3_lane_style_f36.png (style). Color: Loan, An = yellow; Quân, Khánh = white cho cùng một vạch (L4/L5 vs L1/L13). Style: Loan, An = dashed; Khánh = solid cho vạch phải (L5/L6 vs L12); Quân không vẽ vạch phải. Các ca T5a-02, 03, 04 (loại B, B, C). Pre-label gán white/solid.
- **current_rule:** v0 §1 lane: "color white/yellow/other · style★ solid/dashed"; "vạch đứt là một polyline"; §3 A06: "vạch mép mòn, không thấy khoảng đứt đều → style=solid (chỉ khi không thấy khoảng đứt nào)"; §2 quy tắc 3: lane <20 px → outside.
- **problem:** (1) Color: quy tắc chỉ liệt kê giá trị; khi vạch ngả vàng dưới nắng hoặc mòn có hai cách đọc: theo màu quan sát hay theo màu mặc định. (2) Style: A06 nói solid khi không thấy khoảng đứt nào nhưng không nói khi chỉ thấy khoảng đứt ở vài frame/không đều; κ style = 0 ở cặp Loan–Khánh và An–Khánh, TB 0,33. (3) Vạch rất mờ: một người không vẽ, ba người vẽ (lane F1 TB 0,30).
- **proposed_rule:** (1) color: gán theo màu sơn quan sát được ở đoạn rõ nhất của vạch trong clip, một giá trị cho cả track; nếu không phân biệt được white/yellow thì gán other và ghi edge case. (2) style: dashed nếu thấy ít nhất một khoảng trống mặt đường giữa hai vệt sơn thẳng hàng ở bất kỳ frame nào của track; solid chỉ khi không thấy khoảng trống nào ở mọi frame (giữ nguyên chữ A06). (3) Vạch mờ: chỉ vẽ đoạn thấy vệt sơn từ 20 px trở lên (ngưỡng hiện có), không vẽ theo suy đoán; vạch bị bỏ vì quá mờ phải ghi edge case. Không đặt ngưỡng số mới.
- **impact:** Lane: 14 track trong 4 bản; bị ảnh hưởng ít nhất 10 (Loan 4, 5, 6; An 5, 6, 7; Khánh 12, 13; Quân 1, 2). QC: kappa style và lane F1 tính lại ở Round 2.
- **Ví dụ áp dụng đúng/sai:** Đúng: vạch liền bên phải ở f36 thấy vài vệt ngắn có khoảng trống giữa chúng → dashed. Sai: gán solid chỉ vì vạch mòn dù thấy khoảng trống; hoặc gán yellow cho vạch trắng chỉ vì nắng ngả vàng khi đoạn rõ nhất là trắng.
- **status / coach_note:** (để trống)

## F3 — Traffic_light: định nghĩa off khi bộ đếm ngược còn sáng, màu của mũi tên và box không gồm bộ đếm
- **cr_id:** (để trống)
- **team:** G03
- **proposer:** Loan
- **evidence:** clip05_N4 f0–f26 (đèn bên trái, light 3/1/8/7 theo XML Loan/An/Quân/Khánh) và f14–f20 (đèn phải); ảnh evidence/c5_light_f10_16_23.png (f10 mũi tên xanh sáng; f16 mặt đèn tối, đếm ngược "40" sáng); đã xem thêm f18 (light 9 tối hoàn toàn) và f24 (mũi tên xanh sáng, Khánh vẫn gán off). Light 3: Loan off f14-20; Quân, An green; Khánh off f0-26. Light 9: Loan off f14-19; An off f17-19; Quân, Khánh green. Các nhãn này khác nhau chưa đủ để kết luận ai sai ở đoạn tối (có thể coi là nhiễu hoặc giữ pre-label); riêng Khánh off khi mũi tên sáng là sai rõ (f10, f24). Ca T5a-05 (B) và T5a-06 (A).
- **current_rule:** v0 §1: "color: màu đèn tròn chính đang sáng; chỉ có mũi tên sáng thì lấy màu mũi tên"; "off = thấy rõ mặt đèn, không đèn nào sáng"; "Box sát vỏ cụm đèn… không gồm … bộ đếm ngược"; §2 quy tắc 5: "Đổi ≥ 3 frame là đổi thật".
- **problem:** Khi mặt đèn tối 6-7 frame liên tiếp mà bộ đếm ngược vẫn sáng, quy tắc không nói có gán off hay không, và không nói bộ đếm ngược có dùng để suy trạng thái không. An (3 frame), Loan (6-7 frame), Quân (green) khác nhau. κ color đèn TB 0,48; cặp Quân–Loan 0,29.
- **proposed_rule:** (a) off chỉ khi thấy rõ vỏ cụm đèn và mọi đèn của cụm, kể cả mũi tên, đều tối trong ít nhất 3 frame liên tiếp (theo quy tắc 5 hiện có); sáng lại sau 1-2 frame thì giữ màu cũ. (b) Bộ đếm ngược sáng hay tắt không dùng để quyết định màu. (c) Chỉ mũi tên sáng → lấy màu mũi tên (giữ nguyên). (d) Ghi edge case khi đèn tối trong lúc bộ đếm ngược còn sáng. Không đặt ngưỡng số mới.
- **impact:** Traffic_light: 8 track đèn trước trong 4 bản (Loan 2, An 2, Quân 2, Khánh 2); bị ảnh hưởng: Loan 3 và 9, An 1 và 2, Khánh 7. QC: flicker (QCV-22) và kappa color.
- **Ví dụ áp dụng đúng/sai:** Đúng: f10 chỉ mũi tên xanh sáng → green; f16 vỏ đèn tối hoàn toàn 3 frame liên tiếp trở lên dù đếm ngược sáng → off. Sai: off suốt f0-26 dù mũi tên sáng rõ (Khánh), hoặc box gồm cả số đếm ngược (An).
- **status / coach_note:** (để trống)

## F4 — Traffic_sign: biển phụ (supplementary) so với biển hiệu lệnh khi hai biển chồng trên một cột; biển chữ nhật xanh chỉ có chữ
- **cr_id:** (để trống)
- **team:** G03
- **proposer:** Loan
- **evidence:** clip05_N4 f0–f35 (biển tròn xanh có mũi tên dưới biển cấm đi ngược chiều: Loan 11, An 14 = mandatory; Quân 10 = supplementary; Khánh không gán) và f0–f9 (biển chữ nhật xanh hai dòng chữ: Loan 1, An 3 = information; Quân 7, Khánh 1 = other). Ảnh evidence/c6_signs_pole_f10.png, c8_backlights_f33.png (thấy rõ mũi tên), c9_sign1_f1.png. Ca T5a-08 và T5a-09 (loại B).
- **current_rule:** v0 §1 group: "hiệu lệnh = mandatory … chỉ dẫn = information, biển phụ = supplementary. Chưa đủ bằng chứng = other, không đoán"; §3: "Biển phụ … Box riêng supplementary"; §4: "nhiều biển chung một cột, biển dán chồng" → edge case.
- **problem:** Quy tắc không định nghĩa biển phụ bằng hình dạng/chức năng nên một biển tròn xanh đặt dưới biển chính có thể bị đọc là supplementary; và không nói biển chữ nhật xanh chỉ có chữ (kể cả không đọc được) là information hay other. κ group TB 0,29.
- **proposed_rule:** (a) Một biển có hình/màu riêng (tròn, tam giác, vuông) và có ký hiệu riêng thì xếp theo chức năng của chính nó (ví dụ biển tròn xanh có mũi tên = mandatory), không xếp supplementary dù nằm dưới biển khác; supplementary chỉ dùng cho tấm biển chữ nhật nhỏ gắn kèm để bổ sung ý nghĩa cho biển chính. (b) Biển chữ nhật xanh chỉ dẫn mà đọc được chức năng (tên đường, hướng đi) → information; không đọc được chức năng → other, ghi edge case. (c) Biển tên đường: Khánh báo guideline v1 chốt là traffic_sign, group=information [CR-G03-03] (liên kết form này với CR-G03-03; chưa đối chiếu văn bản v1). Không đặt ngưỡng số mới.
- **impact:** Traffic_sign: 7 track bị ảnh hưởng (Loan 1, 11; An 3, 14; Quân 7, 10; Khánh 1). Clip06 và clip02 của Loan có câu hỏi tương tự cho biển tên đường (edge case T3c).
- **Ví dụ áp dụng đúng/sai:** Đúng: biển tròn xanh có mũi tên dưới biển cấm đi ngược chiều → mandatory (box riêng). Sai: gán supplementary cho biển tròn xanh vì nằm dưới biển cấm.
- **status / coach_note:** (để trống)

## F5 — Traffic_light quay lưng bị che một phần: vẫn gán, bật occluded; QCV-21 không được coi là lỗi (liên kết CR-G03-05 do Khánh báo)
- **cr_id:** (để trống)
- **team:** G03
- **proposer:** Loan
- **evidence:** clip05_N4 f31–f35: hai cụm đèn quay lưng nằm sau biển cấm và biển hiệu lệnh trên cột (ảnh evidence/c8_backlights_f33.png). Loan: 2 track back/unknown/occluded (XML 14, 15 = CVAT 211, 213), box >= 8 px; An: 2 track (back, side); Quân, Khánh: không gán. Script team báo QCV-21 [major] "no visible shapes" vì mọi shape của track đều occluded. Quyết định của Khánh: giữ nguyên track 14, 15, là nhãn hợp lệ (bị che một phần, box >= 8 px); QCV-21 là cảnh báo sai của script; đã thêm quy tắc vào guideline v1 [CR-G03-05]. Ca T5a-10, loại B (quy tắc mơ hồ).
- **current_rule:** v0 §3 B02: mặt sau cụm đèn → "traffic_light, facing=back, color=unknown"; §2 quy tắc 2: che một phần → bật occluded. Script QCV-21 coi shape occluded là không nhìn thấy.
- **problem:** Hai quy tắc v0 cho gán track che một phần với occluded=1 nhưng script QC coi track chỉ gồm shape occluded là không có shape nhìn thấy, dẫn tới cờ major sai và yêu cầu xoá nhãn hợp lệ. Quy tắc không nói rõ rằng cụm đèn che một phần mà box >= 8 px vẫn là nhãn hợp lệ.
- **proposed_rule:** Theo quyết định của Khánh: cụm đèn bị che một phần mà box >= 8 px thì giữ track với occluded=1; QCV-21 không áp dụng cho trường hợp này. (Câu chữ chính thức là của guideline v1 CR-G03-05; chép lại đúng văn bản khi có file.)
- **impact:** 4 track trong 4 bản clip05 (Loan XML 14, 15; An 9, 10). QC: QCV-21 báo sai 2 track của Loan.
- **Ví dụ áp dụng đúng/sai:** Đúng: 2 cụm đèn quay lưng f33 lộ một phần sau biển, box >= 8 px → giữ, occluded=1. Sai: xoá track chỉ vì QCV-21.
- **status / coach_note:** (để trống)
