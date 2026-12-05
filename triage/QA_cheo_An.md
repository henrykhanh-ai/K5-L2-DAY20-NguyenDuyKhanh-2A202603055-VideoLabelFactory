# QA chéo vòng chung — phần của An (clip02_C07, clip06_N6)

Theo quyết định của Khánh: QA làm lại một lượt chung, kiểm chéo (không QA clip của mình). Loan: clip01, clip04, clip03, clip07; An: clip02, clip06 (Loan); mỗi clip khoảng 10 shape; tổng ≥ 60 nhãn từ 6 clip riêng; cùng seed 20; ghi commit của XML; Loan gộp một `qc2_sheet.csv` và viết `decision.md`. Mã lỗi: QC1-01…12, QC2-13…20, QCV-21…24 (không dùng QCD).

Chi tiết từng shape: `triage/qc2_sheet_An_clip02_clip06.csv` (cột giống `qc2_sheet.csv` của Loan, thêm `mau`, `xml_commit`, `anh_goc`) để Loan gộp.

## Cách lấy mẫu
- Mẫu: 20 shape = 10 clip02_C07 + 10 clip06_N6, `random.seed(20)` cho từng clip, chọn luân phiên theo lớp (clip02: lane, drivable, traffic_sign; clip06: drivable, traffic_sign), không lấy hai shape cùng track cách nhau < 3 frame.
- XML kiểm: `cvat_export/team_clip02_C07_Loan.xml` (commit **29d808b**) và `cvat_export/team_clip06_N6_Loan_v1guideline.xml` (commit **2a23ace**, bản đã thêm biển tên đường theo CR-G03-03).
- Ảnh: frame cắt từ `clips/main7/*.mp4` (ffmpeg, 5 fps, rộng 1280 px), vẽ XML lên ảnh, phóng to vùng shape. Đây không phải ảnh gốc xuất từ CVAT.

## Kết quả (20 shape)

| Clip | Shape | PASS | Minor | Major | Severe | Chưa xác minh |
|---|---|---|---|---|---|---|
| clip02_C07 | 10 | 8 | 0 | 0 | 0 | 2 |
| clip06_N6 | 10 | 8 | 2 | 0 | 0 | 0 |
| **Tổng** | **20** | **16** | **2** | **0** | **0** | **2** |

- **Minor (2):** clip06 T2 drivable, f46 (biên polygon khoét quanh ô tô trắng ở mép đường) và f16 (polygon cắt qua người đi xe máy đang chạy). Tôi xếp Minor vì xe nằm ở mép polygon; Loan có thể xếp khác.
- **Chưa xác minh (2):** clip02 T3 f46 (biển xanh dưới biển cấm: đĩa tròn `mandatory` hay chữ nhật `information`), clip02 T4 f44 (lane R1 `dashed` ngắn, không thấy rõ vệt sơn ở 1280 px).
- Không có Major hay Severe trong mẫu của An.

## Hạn chế
- Mẫu An chỉ 20 shape; quyết định chung phải gộp với 40 shape trở lên của Loan (clip01, 03, 04, 07) để đủ ≥ 60.
- Kiểm bằng mắt trên ảnh 1280 px, shape nhỏ (< 12 px) khó chắc chắn.
- Mã lỗi: chỉ dùng QC1-01…12, QC2-13…20, QCV-21…24 (không dùng QCD). Trích đề trên Drive không có bảng nghĩa QC1/QC2, nên 2 dòng Minor ghi **QC1-08** theo cách Loan dùng trong `qc2_sheet.csv` (hình/box không sát vật). Loan hoặc Khánh xác nhận mã này, nếu khác thì sửa cột `error_code`.
- Kết luận (Release, Hold, Rework) do Loan viết trong `decision.md` sau khi gộp mẫu, không phải ở đây.

## Cập nhật sau khi Loan gộp (decision.md, af93b86)
- Loan đã gộp 20 shape của An vào `qc2_sheet.csv` (60 shape: Loan 40 + An 20). Kết quả toàn lô: PASS 41, lỗi nặng 2, lỗi chính 4, lỗi nhẹ 2, chờ CR 6, chưa xác minh 5 → Rework (đề xuất).
- Loan ghi: vùng lái (drivable) thuộc QC1-07 (mức chính), nên 2 lỗi nhẹ của An (QC1-08, clip06 T2) có thể phải xếp thành lỗi chính; khi đó Major 6/60 = 10,00 %. Cần Khánh xác nhận mã và mức; nếu xếp lại thì sửa cột `error_code` và `severity` trong `triage/qc2_sheet_An_clip02_clip06.csv` và `qc2_sheet.csv`.
