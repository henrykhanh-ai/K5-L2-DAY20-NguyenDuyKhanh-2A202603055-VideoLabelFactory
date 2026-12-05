# Nháp câu chữ cho form CR (tham khảo cho T5b — CHƯA phải quy tắc)

Nguồn: 3 điểm đồng thuận thấp nhất trong `iaa_report.md` (IAA v0) và các ca EC-07 trong `edge_cases.csv`. Loan (T5b) chọn, sửa câu chữ và gửi form; Khánh chỉ đưa vào `guideline_v1.md` khi coach Approve.

## Nháp 1 — drivable (IAA F1 TB 0,24; κ area_type 0)
- **evidence:** clip05_N4 f30–49 (dải phân cách bắt đầu ~f26, kết thúc ~f46); clip07_N5 f0–49 (camera đứng yên).
- **current_rule:** v0 §1: 1 track `direct` (làn đang đi) + tối đa 1 `alternative` mỗi bên; không gán làn ngược chiều, vỉa hè.
- **problem:** 4 người đọc "làn đang đi" theo 4 cách: cả mặt đường cùng chiều / chỉ làn giữa 2 vạch / tách theo từng mảnh pre-label / bỏ qua. Ở giao lộ không có vạch thì không xác định được biên làn; camera đứng yên thì không có "xe mình".
- **proposed_rule (gợi ý):** (a) `direct` = toàn bộ phần đường cùng chiều nằm giữa mép phải đường và dải phân cách/vạch tim; chỉ tách `alternative` khi có vạch làn liền nhìn thấy. (b) Trong giao lộ không vạch: `direct` phủ vùng xe sẽ đi qua để tới làn ra; không gán `alternative`. (c) Dải phân cách, bồn cây, vỉa đỏ-trắng: luôn nằm ngoài polygon. (d) Camera cố định: 1 `direct` = mặt đường đi được trong khung; tối đa 1 `alternative` mỗi bên cho nhánh đường rẽ.
- **impact:** drivable ở cả 7 clip; ước 4 bản clip05 + clip03 (Quân 4 direct) + clip07.

## Nháp 2 — lane (IAA F1 TB 0,32; κ style = 0)
- **evidence:** clip05_N4 f14–42 (vạch phải mờ), f45–49 (vạch xa bên phải); clip02_C07 f0–36.
- **current_rule:** v0 §1 + §3 A05/A06/A07.
- **problem:** người vẽ, người không vẽ vạch mờ/ngắn; `style` solid/dashed khác nhau khi chỉ thấy 1–2 vệt đứt.
- **proposed_rule (gợi ý):** vẽ `lane` khi vệt sơn dài ≥ 20 px và thấy ở ≥ 3 frame liên tiếp; `style=dashed` khi thấy ≥ 2 vệt sơn cách nhau trên cùng đường thẳng trong một frame, ngược lại `solid`; vạch mờ còn thấy vệt thì vẫn vẽ.
- **impact:** lane ở clip02, 05, 06 (Loan clip06 chưa có lane).

## Nháp 3 — thuộc tính biển và màu đèn (κ group 0,33; κ color 0,48)
- **evidence:** clip05_N4 biển ở dải phân cách f34–49 (cấm quay đầu, cấm đi ngược chiều, biển mặt sau); clip07_N5 đèn gần bên phải f45–49.
- **current_rule:** v0 §1 group theo chức năng QCVN 41; chưa đủ bằng chứng = `other`; color theo đèn tròn chính.
- **problem:** cùng một biển người gán `prohibitory`, người gán `other`; biển mặt sau người gán group, người gán `other`. Màu đèn khi chói/xa: người `unknown`, người đoán màu.
- **proposed_rule (gợi ý):** bảng ví dụ 1 dòng mỗi nhóm (cấm = viền đỏ nền trắng; hiệu lệnh = nền xanh tròn; cảnh báo = tam giác vàng; chỉ dẫn = vuông/chữ nhật xanh; bảng tên đường = `information`); biển mặt sau luôn `group=other, facing=back`; đèn: chỉ gán màu khi bóng sáng cao ≥ 3 px, ngược lại `unknown`; đổi màu ở 1–2 frame cuối clip mà không quay lại màu cũ thì tính là đổi thật (EC-07-04).
- **impact:** traffic_sign ở clip04, 05, 06, 07; traffic_light ở clip03, 05, 07.

## Nháp 4 (tuỳ chọn) — overlay/logo video (EC-07-03)
- **proposed_rule:** overlay/logo/phụ đề của video không gán nhãn nào; nhãn bên dưới vẽ như không bị che.

## Nháp 6 — màu vạch lane khi mòn / dưới nắng (CR-G03-06, từ T5a-02)
- **evidence:** clip05_N4 f16–42, vạch liền bên trái (cùng hình học: Loan–Quân lệch 0,0 px, An 2,2 px); Loan và An gán `color=yellow`, Quân và Khánh gán `white`. Ảnh f30: vạch màu vàng nhạt/be dưới nắng, bị mòn.
- **current_rule:** v0/v1 §1 lane: "color white/yellow/other"; không có quy tắc khi màu không rõ.
- **problem:** 2 – 2 người gán hai màu khác nhau cho cùng một vạch; màu nhìn thấy đổi theo frame (nắng, bóng), dễ gán theo frame đang xem.
- **proposed_rule:** `color` lấy theo đoạn vạch rõ nhất trong cả track, không theo frame chói/bóng; còn thấy sắc vàng ở đoạn rõ nhất = `yellow`; vẫn không phân biệt được = `other`; `color` cố định cả track.
- **impact:** lane clip05 (vạch L1 ở 4 bản Round 1, 2 bản R2, gold); các clip khác: rà lại vạch tim mòn nếu có.
