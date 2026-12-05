# 5 form CR chính thức (nội dung lấy từ tab "Đề xuất cập nhật" của Sheet lớp, khớp changelog.md; trạng thái ở Sheet: "Chờ coach")
Link Form: https://docs.google.com/forms/d/1YkiY0dVLcGy8WmyPPHUbd4U3EhLcmElfqadddmaJRh0/viewform
Trường: team, proposer, evidence, current_rule, problem, proposed_rule, impact, cr_id. team = G03, proposer = Loan. Mỗi CR gửi một lần.

## CR-G03-01 (drivable)
- evidence: clip05_N4 f30–49 (dải phân cách); clip07_N5 f0–49 (camera cố định). IAA v0 drivable F1 0,40
- current_rule: v0 §1: drivable theo vai trò — 1 direct (làn đang đi) + tối đa 1 alternative mỗi bên
- problem: 4 người đọc "làn đang đi" 4 cách (cả mặt đường cùng chiều / chỉ làn giữa 2 vạch / tách theo mảnh pre-label); giao lộ không vạch và camera cố định không xác định được biên làn
- proposed_rule: direct = toàn bộ phần đường cùng chiều giữa mép phải và dải phân cách/vạch tim; alternative chỉ khi có vạch làn liền; giao lộ không vạch: không alternative; camera cố định: 1 direct + tối đa 1 alternative/bên; dải phân cách, bồn cây, vỉa đỏ-trắng luôn ngoài polygon
- impact: drivable 7 clip; ưu tiên 4 bản clip05, clip03, clip07
- cr_id: CR-G03-01

## CR-G03-02 (lane)
- evidence: clip05_N4 f14–42, f45–49; clip02_C07 f28–49 (lane 80/212). IAA v0 lane F1 0,30, κ position 0,50, κ style 0,33
- current_rule: v0 §1: polyline trên tâm vệt sơn; position theo mốc x = 640; style không có định nghĩa
- problem: Người vẽ, người không vẽ vạch mờ/ngắn; vạch xa sát x = 640 bị đẩy L1↔R1; solid/dashed khác nhau khi chỉ thấy 1–2 vệt
- proposed_rule: Chỉ vẽ lane khi vệt sơn ≥ 20 px và thấy ≥ 3 frame liên tiếp; vạch xa (y < 600) sát x = 640 gán position theo vai trò so với làn xe; dashed khi trong một frame thấy ≥ 2 vệt cách nhau, ngược lại solid
- impact: lane clip02, 05, 06
- cr_id: CR-G03-02

## CR-G03-03 (thuộc tính đèn/biển)
- evidence: clip05_N4 f34–49 (biển dải phân cách); clip06_N6 f0–36 (bảng tên đường); clip07_N5 f48–49 (đèn đổi cuối clip). IAA v0 κ group 0,29, κ color 0,48
- current_rule: v0 §1: group theo chức năng QCVN 41, chưa đủ bằng chứng = other; color = đèn tròn chính đang sáng; §2 q.tắc 5: đổi ≥ 3 frame là đổi thật
- problem: Cùng một biển người gán prohibitory, người other; bảng tên đường chưa rõ có là traffic_sign; màu đèn khi chói/xa người unknown người đoán; đổi màu ở cuối clip không kiểm được ≥ 3 frame
- proposed_rule: Bảng ví dụ nhóm biển (cấm = tròn viền đỏ; hiệu lệnh = tròn xanh; cảnh báo = tam giác; chỉ dẫn = vuông/chữ nhật xanh, gồm bảng tên đường); mặt sau đèn/biển luôn facing=back + unknown/other; chỉ gán màu khi bóng sáng ≥ 3 px; đổi ở 1–2 frame cuối clip không quay lại = đổi thật
- impact: traffic_sign clip04–07; traffic_light clip03, 05, 07
- cr_id: CR-G03-03

## CR-G03-04 (overlay/logo)
- evidence: clip07_N5 f0–17 (ô "SUBSCRIBED" của YouTube đè đáy ảnh)
- current_rule: v0 §4: chữ/logo che mặt đường là ca chưa rõ
- problem: Pre-label gán nhầm overlay thành traffic_sign và mảnh drivable; chưa có quy tắc
- proposed_rule: Overlay/logo/phụ đề của video không gán nhãn nào; nhãn bên dưới vẽ như không bị che
- impact: clip07 (2 track đã xoá ở Round 1)
- cr_id: CR-G03-04

## CR-G03-05 (occluded suốt đời)
- evidence: clip05_N4 bản Loan track 14/15 (CVAT 211/213) f32–35: đèn mặt sau bị biển che một phần, box 17×27 → 43×130 px
- current_rule: v0 §2 quy tắc 2: che một phần → bật occluded; không nói track occluded suốt đời có hợp lệ không
- problem: check_tracks.py coi occluded là không thấy → báo QCV-21 major cho nhãn hợp lệ; có người sẽ xoá nhầm
- proposed_rule: occluded = bị che một phần nhưng vẫn thấy; track occluded suốt đời vẫn hợp lệ nếu phần thấy ≥ ngưỡng (đèn/biển ≥ 8 px); chỉ outside mới là không thấy
- impact: giữ 2 track của Loan; sửa check_tracks.py
- cr_id: CR-G03-05
