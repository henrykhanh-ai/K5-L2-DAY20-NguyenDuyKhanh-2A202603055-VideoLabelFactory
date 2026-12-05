# Phương pháp lấy mẫu QA kiểm chéo (60 shape, seed 20)

- Lệnh: `python scripts_loan/sample_lot_qa.py --seed 20 --per-clip 10 --exclude clip05_N4 --id-prefix XQ-S --an-clips clip02_C07 clip06_N6 --out loan_review/T6d_cross/sample_list_cross_seed20.csv` (chỉ đọc XML; không dùng thông tin nhãn đúng/sai; chưa xem ảnh khi chạy).
- Seed 20, `random.Random(20)`. **Cần An xác nhận lại seed và danh sách trước khi An QA** (yêu cầu leader: "thống nhất với An trước").
- SHA-256 file mẫu đầy đủ (`sample_list_cross_seed20.csv`): `89cca634d10bc1073dcbd24b1f1206bd06471e7edaf84d125d1f587cfc025824`.
- SHA-256 file giao An (`an_handover_20shapes.csv`): `da9e1bd3cd97bd228afc932d434d859b5945234d6287904244b481515f347a8c`.
- Quần thể: mọi (clip, track, frame) có hình, không `outside`, kể cả frame nội suy: clip01 250 · clip02 125 · clip03 450 · clip04 472 · clip06 209 · clip07 638. **Không có clip05** (đánh giá riêng với team-gold).
- Chia: 10 shape/clip × 6 clip = 60. Trong clip: mỗi lớp có mặt ≥ 1 shape, phần còn lại chia theo số track của lớp (largest remainder). Trong lớp: chọn track chưa lấy (xáo theo seed), tối đa 3 shape/track; frame: chia clip thành 3 phần (f1–17, f18–34, f35–50), ưu tiên phần ít mẫu nhất, rồi frame ngẫu nhiên mà track có hình.
- Phân công người kiểm (không ai tự QA clip của mình): Loan kiểm clip01 (An), clip04 (An), clip03 (Quân), clip07 (Khánh) = 40; An kiểm clip02 (Loan), clip06 (Loan) = 20.
- Số mẫu không phải điều chỉnh (đủ đối tượng ở cả 6 clip).
- Giới hạn đã biết, **không lấy lại mẫu**:
  - clip01, clip02, clip06 chỉ có 5 track/clip nên mỗi track bị lấy 2 shape; clip02 có hai cặp frame sát nhau (T2 f46/f48, T3 f49/f50) nên gần như trùng thông tin.
  - Mẫu chùm theo track (clip03 10/25 track, clip04 10/29, clip07 10/13); chưa đo false negative toàn clip.
  - Phân bố theo lớp không tỉ lệ với số shape (mỗi lớp có ≥ 1 mẫu): tỷ lệ lỗi theo mẫu **không** suy ra tỷ lệ chính xác của cả quần thể.

## XML chính thức (origin/main 0d0a227)

| clip | file | commit gần nhất | SHA-256 (16 đầu) |
|---|---|---|---|
| clip01_C01 (An) | team_clip01_C01_An.xml | 3e550c4 | 6a4dcae1831888ac |
| clip02_C07 (Loan) | team_clip02_C07_Loan.xml | 29d808b | ad709216f82738c0 |
| clip03_C03 (Quân) | team_clip03_C03_Quan.xml | 038b073 | 4f141b8c852c4a98 |
| clip04_N2 (An) | team_clip04_N2_An.xml | 84d7a5c | ea48030273e387a5 |
| clip06_N6 (Loan) | team_clip06_N6_Loan_v1guideline.xml | 2a23ace | 2dbdb58cd4bee1df |
| clip07_N5 (Khánh) | team_clip07_N5_Khanh.xml | 038b073 | c6bfc7c83e1fef4b |

Cả 6 file khớp working tree với origin/main (không có thay đổi cục bộ). "XML chính thức" ở đây là phiên bản mới nhất trên origin/main; nếu leader chốt phiên bản khác, mẫu cần đối chiếu lại.
