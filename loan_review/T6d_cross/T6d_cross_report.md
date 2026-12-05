# QA kiểm chéo theo quyết định của leader — phần Loan (DRAFT, chờ kết quả An)

> Trạng thái 05/12 (cập nhật): An đã push `triage/qc2_sheet_An_clip02_clip06.csv` và `triage/QA_cheo_An.md` (commit ce3033f, 5e1ca6c; origin/main 7bd67f0). Đã gộp đủ 60 shape; mục 10 dưới đây là kết quả chung. Các mục 5–9 là phần Loan viết trước khi có kết quả của An.

Ngày 05/12/2026 · origin/main 0d0a227 · seed 20 · 60 shape (Loan 40, An 20). **Đây là bản nháp: chưa có kết quả 20 shape của An, chưa chốt decision.md.** Phương án này thay phương án 63 shape; kết quả 63 shape và 4 vòng clip01/04 được giữ nguyên trong `loan_review/history/` và `loan_review/T6d_lot/`.

## 1. Tài liệu chính thức đã đọc

| Tài liệu | Nguồn | Dùng để |
|---|---|---|
| `Phieu_QC2_mo_rong_va_mau_memo.txt` | Drive Khánh chia sẻ (11920hPmIqFVnLshzHnOhy6GK_3HDvUYC) | QCV-21…24 + severity, quy tắc quyết định, mẫu memo 5 dòng, barem, điều kiện ảnh |
| `frames_clip03_C03.zip`, `frames_clip07_N5.zip` | cùng thư mục | ảnh QA clip03/07 |
| `day11-ly-thuyet.pdf` (slide 59–61, Phiếu QC 1) | Drive (thư mục Day 11) | QC1-01…12 nguyên văn + severity |
| `Lab_Day_20.html` (bản nhóm) | máy Loan | khung Task 6, chỉ nhắc QC2-13…20 |
| Guideline v0 (hiệu lực), v1 nháp, `cr_drafts.md`, `iaa_v1/` | repo | quy tắc, CR chờ duyệt, số IAA |

**Giới hạn đã được leader Khánh xác nhận (nguyên văn):** "Định nghĩa QC2-13…20 và qc_severity_road_v1.0.md chưa có trong tài liệu nhóm; lỗi được gán theo QC1-01…12 (Day 11) và QCV-21…24 (đề Day 20)". Không tìm tiếp.

**Không tìm thấy** định nghĩa QC2-13…20 trong thư mục của Khánh, Lab, hoặc Day 11 (Day 11 chỉ nói "Ngày 20, Phiếu QC 2 mở rộng với ô đỗ, vạch trên mặt đường, ca mưa và đêm"). Cần file: slide/phiếu **Day 20 "Phiếu QC 2"** (Drive nhóm không có `day20-ly-thuyet.pdf`). QC2-13…20 **chưa được chấm**; kết quả này **không** có nghĩa là không có lỗi QC2.

## 2. Bảng mã lỗi (nguyên văn tài liệu, không tự đặt)

| Mã | Nhóm | Kiểm gì | Mức |
|---|---|---|---|
| QC1-01 | Ảnh, camera | Tag camera đúng; đúng guideline của camera đó được áp dụng | nặng |
| QC1-02 | Làn | Đủ L1 và R1 khi thấy được; không thiếu vạch nào của làn đang đi | nặng |
| QC1-03 | Làn | position đúng; không đổi nhầm L1/L2, không gán vạch ô đỗ thành lane | nặng |
| QC1-04 | Làn | Polyline theo tâm vạch, lệch ≤ 5 px; vẽ từ gần ra xa; dừng đúng chỗ | chính |
| QC1-05 | Làn | Vạch đứt là một polyline; đoạn bị che ngắn được nối và bật occluded | chính |
| QC1-06 | Làn | style, color, kind đúng | chính |
| QC1-07 | Vùng lái | Không tràn lên lề, vỉa hè, thân xe mình, phần sau cọc; direct/alternative đúng | chính |
| QC1-08 | Đèn | Đủ đèn từ 8 px; box sát vỏ đèn; color đúng màu đang sáng | nặng nếu sai màu đèn front |
| QC1-09 | Đèn, biển | facing, type, group đúng; biển phụ có box riêng | chính |
| QC1-10 | Biển | Không gán hình in, ảnh phản chiếu; đủ biển từ 8 px | chính |
| QC1-11 | Fisheye | Polyline theo cung trên ảnh, đủ điểm; edge_zone | chính |
| QC1-12 | File | Xuất CVAT for images 1.1, mở lại được, đúng tên label và thuộc tính | nhẹ · nặng nếu không mở được |
| QC2-13…20 | (Day 20) | **chưa có định nghĩa trong tài liệu nhóm** | — |
| QCV-21 | ID | Cùng vật thể một ID xuyên suốt clip; không gộp hai vật thể một ID | chính |
| QCV-22 | Thuộc tính | Không flicker: đổi thuộc tính chỉ khi đổi thật | chính |
| QCV-23 | Hình học | Polyline/polygon không giật giữa hai frame liền kề (nhảy > 10 px không do chuyển động xe) | nhẹ |
| QCV-24 | Vòng đời track | Track bắt đầu/kết thúc đúng lúc vật thể vào/ra khung; bị che thì dùng occluded | chính |

Mức: nặng = sai quyết định của xe/cả lô; chính = làm model học lệch; nhẹ = không đổi kết quả. QCD không dùng. QC1-11 (fisheye) không áp dụng cho dữ liệu này.

## 3. Đối chiếu ảnh Drive clip03/07

- SHA-256 ZIP clip03 = `12281032ca1756f3117268b559e28716e84c209c8e0a9ca04717441f94f507fb` (tiền tố 12281032, hậu tố 07fb khớp); ZIP clip07 = `43a63d8fc6b269f700fe81e04b224c0aa2c0aa0665ffa074f82d0dda054c7abe` (43a63d8f…7abe khớp). Mỗi ZIP 50 frame, 1280×720.
- So với ảnh tự trích từ mp4 (cùng index): ảnh Drive là JPEG, ảnh tự trích là PNG, nên không khớp từng pixel. PSNR trung bình clip03 41,2 dB (min 40,5), clip07 30,1 dB (min 29,1); mọi frame khớp đúng chỉ số (không lệch frame). Ảnh Drive clip07 nén nặng, chi tiết nhỏ (đèn, biển nhỏ) bị mất; với đèn T4/T9 và biển T6/T8 tôi đối chiếu thêm ảnh mp4 và ghi rõ trong `evidence_note`.
- Ảnh gốc nằm ở `E:\Day20_data\QA_official\` (ngoài repo). **Không đưa lên GitHub.**

## 4. Seed, thuật toán, 60 shape

Xem `sampling_method_cross.md`, `sample_list_cross_seed20.csv` (SHA-256 `89cca634…5824`). 10 shape × 6 clip, không có clip05, tối đa 3 shape/track, phân tầng clip → class → track → frame. Việc thống nhất seed với An **chưa xác nhận** (cần An trả lời).

## 5. Kết quả 40 shape của Loan (`qc2_sheet_loan40.csv`)

| clip (annotator) | PASS | MAJOR | SEVERE | CHỜ CR | CHƯA XÁC MINH |
|---|---|---|---|---|---|
| clip01_C01 (An) | 6 | 0 | 0 | 4 | 0 |
| clip03_C03 (Quân) | 5 | 1 | 2 | 0 | 2 |
| clip04_N2 (An) | 9 | 0 | 0 | 0 | 1 |
| clip07_N5 (Khánh) | 5 | 3 | 0 | 2 | 0 |
| **Tổng** | **25** | **4** | **2** | **6** | **3** |

Mỗi shape một kết quả duy nhất. Trong 40 shape: lỗi nặng 2 (5,0%), lỗi chính độc lập CR 4 (10,0%), chờ CR 6 (15,0%), chưa xác minh 3 (7,5%), nhẹ 0 ở cấp shape. Đây là số của **nửa mẫu do Loan kiểm**, không phải tỷ lệ chung của mẫu 60 shape và không phải tỷ lệ của toàn bộ quần thể.

### Lỗi theo người chịu trách nhiệm

| Người | Shape | Mã · mức | Bằng chứng ngắn | Cần sửa |
|---|---|---|---|---|
| Quân (clip03) | XQ-S025 · T4 · f1 · traffic_light front | QC1-08 · nặng | 3 bóng tối (cả f2), nhãn green; bóng T6 cùng khung vẫn sáng nên không phải phơi sáng | color=off/unknown, kiểm f1–f2 |
| Quân | XQ-S027 · T14 · f29 · traffic_light front | QC1-08 · nặng | bóng sáng là mũi tên trái vàng, nhãn red; track giữ red khi mũi tên vàng nhấp nháy (f29/32/44) | xem lại quy ước đèn mũi tên nhấp nháy; sửa color theo bóng sáng |
| Quân | XQ-S021 · T1 · f6 · drivable direct | QC1-07 · chính (+ QCV-23 nhẹ cấp track) | polygon co về vạch dừng ở f6 (f5, f7 đủ mặt đường); khoét viền SUV/xe máy | vẽ lại f6, lấp vùng quanh xe |
| Quân | XQ-S022, S023 · T19 f31, T23 f50 · lane | chưa xác minh | vệt trắng mờ/mảnh vệt ngắn, không đủ bằng chứng | Quân xác nhận vạch có thật, style, position |
| Khánh (clip07) | XQ-S052 · T11 · f33 · drivable direct | QC1-07 · chính | khoét quanh nhóm xe máy đỗ trên mặt đường | lấp vùng xe |
| Khánh | XQ-S059 · T6 · f42 · traffic_sign | QCV-24 · chính | biển bị người lái che (f42), SUV che (f50), occluded=0; box nằm trên mặt người | occluded=1 ở frame bị che |
| Khánh | XQ-S060 · T8 · f19 · traffic_sign | QC1-09 · chính | biển chỉ dẫn xanh vuông gán group=other; cấp track: f49 bị che nhưng occluded=0 (QCV-24, không tính lại) | group=information (cả track), occluded ở f49 |
| An (clip01/04) | XQ-S036 · T15 · f16 | chưa xác minh | occluded=1 khi biển ra khỏi khung bên phải; guideline chưa nói rõ | An/leader chốt quy tắc biển bị cắt mép khung |
| An | clip04 T9 (cấp track, ngoài mẫu) | QCV-22 · chính (cấp track) | color=unknown ở f38–f40 dù bóng xanh đã sáng rõ, đổi green ở f41; shape mẫu S033 (f48) PASS | sửa f38–f40 |

### Lỗi phụ thuộc CR đang chờ coach (không phải quy tắc có hiệu lực)

- clip01 (An): XQ-S001, S002 (T3 direct), S003, S004 (T4 alternative): đúng theo v0, chỉ là lỗi QC1-07 nếu coach duyệt CR-G03-01. Không tính vào Major.
- clip07 (Khánh): XQ-S051 (T10), S053 (T12) alternative cho camera cố định: quy tắc nằm ở CR-G03-01(d); chưa có quy tắc đã duyệt, không kết luận lỗi.

### Lỗi cấp track khác (ghi riêng, không nhân vào tỷ lệ shape)

clip03 T1 nhảy 155–259 px ở f16→17 và f27→28 (QCV-23 nhẹ, chưa phân biệt hết phần do xe chuyển động); clip03 T14 giữ red khi mũi tên vàng (QCV-22). Chưa quét QCV-21 (ID) toàn clip.

### Kiểm tra lại (05/12, sau xác nhận của leader)

- **2 Severe:** T4 f1–f2 tối ở cả ảnh Drive (gamma 0,4) lẫn mp4; T6 cùng khung vẫn có mũi tên xanh sáng nên không phải phơi sáng; QC1-08 ghi "nặng nếu sai màu đèn front" và T4 là front. T14: xem 6 frame (f20, 26, 32, 38, 44, 50) và f29: mũi tên vàng sáng ở f29/32/44, nhãn red không đổi cả track, guideline v0 yêu cầu màu theo bóng đang sáng. Giữ nguyên hai Severe; mức nặng vẫn cần Quân/leader xác nhận.
- **4 Major độc lập:** S021 (so f5, f6, f7 và vạch dừng), S052 (hình khoét quanh xe máy trên mặt đường, quy tắc v0), S059 (ảnh mp4 f38/f42/f50, track không có frame occluded), S060 (ảnh mp4 f13–f45, quy tắc group v0). Giữ nguyên.
- **6 ca CR-G03-01:** giữ riêng, không là Major khi CR chưa duyệt.
- **QCV-21:** chạy `scripts_loan/qcv21_check.py` trên mọi track thuộc mẫu của Loan (clip01 5, clip03 10, clip04 10, clip07 10 track): không có track nào bắt đầu ngay sau khi track cùng lớp kết thúc ở gần (nghi tách ID), và không có cặp biển/đèn chồng IoU > 0,5 (nghi trùng ID). Đây là kiểm bằng quy tắc hình học, chưa xem toàn bộ video từng track; chỉ kết luận "không phát hiện lỗi QCV-21 ở các track thuộc mẫu Loan".

## 6. Phân tích theo barem (tạm thời, không phải quyết định)

- Barem: mẫu < 60 → kiểm thêm; ≥ 1 lỗi nặng → Rework; lỗi chính > 5% → Rework; ca mơ hồ chưa duyệt → Hold; còn lại Release.
- Hiện mới 40/60 shape có kết quả (< 60). Riêng nửa của Loan đã có 2 lỗi nặng, nên điều kiện "≥ 1 lỗi nặng" đã thoả bất kể kết quả của An, **nếu Quân/Khánh/leader không bác bỏ mức nặng của S025 và S027**. Lỗi chính độc lập 4/40 = 10,0% cũng đã > 5% (tuy mẫu chung sẽ chia cho ≥ 60).
- Tôi **không chốt** quyết định: decision.md để DRAFT, phần quyết định để trống, cho đến khi An hoàn thành 20 shape và hai bên gộp kết quả.

## 7. IAA v1 và CR (số liệu chính thức mới nhất, f49c7eb)

F1 Khánh–Quân 0,297 → 0,740; drivable 0 → 1,000; lane 0,153 → 0,220; đèn 0,882 → 0,842; biển 0,339 → 0,776; kappa color 0,326 → 0,827; kappa group 0,125 → 0,428; kappa facing 1,000 → 0,498. Overlap clip05 so với team-gold (số của leader trong TXT): Khánh R2 F1 0,835, Quân R2 F1 0,810. Clip05 là bản team-gold đề xuất, **chờ leader xác nhận**.

**Tình trạng Form và coach (xác minh 05/12 qua ChatGPT đọc trực tiếp tab "Đề xuất cập nhật (Form)"):** hiện chỉ có CR-G03-04 (Loan) và CR-G03-06 (Khánh). Chưa thấy CR-G03-01, 02, 03, 05; chưa có xác nhận coach duyệt. Loan không tự đọc được Sheet (connector chưa cấp quyền). Vì vậy 6 ca chờ CR-G03-01 chưa tính Major.

## 8. Đầu vào còn thiếu để chốt decision.md

1. Kết quả QA 20 shape của An (clip02, clip06) và xác nhận seed/danh sách.
2. Định nghĩa QC2-13…20 (phiếu QC2 Day 20); trước đó phải ghi rõ "QC2 chưa chấm".
3. Quân/Khánh/An xác nhận hoặc bác bỏ các lỗi ở mục 5 (đặc biệt hai lỗi nặng S025 và S027 và ba shape chưa xác minh).
4. Kết quả coach cho CR-G03-01…06; leader xác nhận team-gold clip05 và phiên bản XML chính thức.
5. Tình trạng Form (đọc được tab Form hoặc leader xác nhận).
6. Gộp CSV (đủ 6 clip, ≥ 60 shape, không trùng ID, không tự QA clip của mình).

## 9. An toàn dữ liệu

Ảnh Drive/ảnh trích chỉ ở `E:\Day20_data\`, không thêm vào git. Ảnh minh hoạ cho slide phải làm mờ biển số/mặt người trước khi dùng.

## 10. Kết quả chung 60 shape (tính từ `qc2_sheet_cross60.csv`; thống kê ở `summary_cross60.txt`)

Câu leader yêu cầu ghi nguyên văn: "Định nghĩa QC2-13…20 và qc_severity_road_v1.0.md chưa có trong tài liệu nhóm; lỗi được gán theo QC1-01…12 (Day 11) và QCV-21…24 (đề Day 20)".

| | số | % của 60 |
|---|---|---|
| PASS | 41 | 68,33% |
| Minor | 2 | 3,33% |
| Major độc lập | 4 | 6,67% |
| Severe | 2 | 3,33% |
| Chờ CR-G03-01 (không tính Major) | 6 | 10,00% |
| Chưa xác minh | 5 | 8,33% |

Kiểm: 60 dòng, 6 clip riêng, không có clip05, 0 ID trùng, không ai tự QA clip của mình (Loan: clip01, 03, 04, 07; An: clip02, 06), XML cùng phiên bản (clip01 3e550c4, clip02 29d808b, clip03 038b073, clip04 84d7a5c, clip06 2a23ace, clip07 038b073). Đây là tỷ lệ trong mẫu, không phải độ chính xác của toàn bộ quần thể.

### Đối chiếu 20 shape của An với danh sách bàn giao
- Cùng seed 20, 10 shape/clip, đúng clip, XML commit khớp (29d808b, 2a23ace) và cả 20 shape tồn tại, đúng class/thuộc tính trong XML (kiểm bằng script, frame tính từ 1).
- **Danh sách khác nhau:** chỉ **1/20** shape trùng đúng (clip06 T2 drivable f47). Cặp (clip, class, track) trùng 8/8 track của An nằm trong tập track bàn giao, nhưng frame khác. Nguyên nhân: An dùng `random.seed(20)` từng clip, luân phiên lớp, không lấy hai shape cùng track cách < 3 frame; bàn giao dùng `sample_lot_qa.py` (phân tầng lớp/track/phần clip, ≤ 3 shape/track). Cùng seed không cho cùng danh sách khi thuật toán khác.
- Phương pháp của An vẫn đủ yêu cầu đề (10 shape/clip, 2 clip riêng của Loan, không tự QA, cùng seed). Không sửa ID hay kết quả của An; **xin Khánh xác nhận cho gộp hai phương pháp**. Ghi hai phương pháp ở cột `phuong_phap_mau`.
- Nguồn ảnh của An: frame cắt từ mp4 (5 fps, 1280 px), không phải ảnh xuất từ CVAT; đã nêu trong ghi chú của An.
- **Mã lỗi của An:** hai dòng Minor (clip06 T2 f47 và f17, polygon khoét quanh ô tô/người đi xe máy) ghi QC1-08. Theo phiếu chính thức, vùng lái là QC1-07 (mức chính); QC1-08 là đèn. Tôi giữ nguyên kết quả của An và chỉ chuẩn hoá từ vựng cột `ket_qua`/`severity` (bản gốc ở `ket_qua_goc`, `severity_goc`). Nếu An hoặc Khánh xếp lại là QC1-07 chính thì Major = 6/60 = 10,00%; quyết định không đổi.

### Theo annotator (số lượng trong mẫu)
- An (clip01, clip04; 20 shape): PASS 15, chờ CR 4 (clip01), chưa xác minh 1 (clip04 T15 f16).
- Quân (clip03; 10): Severe 2 (T4 f1, T14 f29), Major 1 (T1 f6), chưa xác minh 2 (T19, T23 lane).
- Khánh (clip07; 10): Major 3 (T11 f33 QC1-07, T6 f42 QCV-24, T8 f19 QC1-09), chờ CR 2 (T10, T12 alternative), PASS 5.
- Loan (clip02, clip06; 20; do An kiểm): PASS 16, Minor 2 (clip06 T2), chưa xác minh 2 (clip02 T3 f47 biển xanh, T4 f45 lane).

### Barem
Mẫu 60 ≥ 60; có lỗi nặng (≥ 1 → Rework); lỗi chính 6,67% > 5% → Rework. Quyết định đề xuất: **Rework** (đề xuất nghiệm thu theo phạm vi và rubric hiện có). Điều kiện còn mở: Khánh xác nhận gộp hai danh sách mẫu; Quân xác nhận mức nặng của hai lỗi đèn; coach duyệt/bác CR-G03-01. Hai lỗi nặng vẫn đủ để quyết định Rework dù tỷ lệ lỗi chính thay đổi thế nào.

### Cập nhật 05/12 (Form CR)
Tab Form chỉ có CR-G03-04 (Loan) và CR-G03-06 (Khánh); chưa thấy CR-G03-01, 02, 03, 05; chưa có coach duyệt. Kết quả 60 shape giữ nguyên (PASS 41, Minor 2, Major 4 = 6,67%, Severe 2, chờ CR 6, chưa xác minh 5). Quyết định Rework ở mức **đề xuất nghiệm thu**, chờ Khánh xác nhận (a) phương pháp sampling của An được gộp và (b) mã/mức của hai lỗi Minor của An.
