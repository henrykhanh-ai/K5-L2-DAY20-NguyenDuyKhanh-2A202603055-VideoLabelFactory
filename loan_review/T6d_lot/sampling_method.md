# Phương pháp lấy mẫu QA lô (T6d_final)

- Script: `scripts_loan/sample_lot_qa.py --seed 20 --per-clip 9 --out loan_review/T6d_lot/sample_list_seed20.csv` (chỉ đọc XML).
- Seed thực tế: **20** (giữ seed của các vòng trước, ấn định trước khi xem bất kỳ nhãn nào); `random.Random(20)`; duyệt clip và lớp theo thứ tự tên.
- File danh sách: SHA-256 `497aa244035b49440f774812dadf4bcc4564f2e5c445d9dd3f5d93beddefe419` (tạo trước khi QA; không lấy lại mẫu).
- XML: xem `lot_manifest.csv` (commit, MD5, SHA-256). clip05 = team-gold, không gộp R2_Khanh/R2_Quan.
- Quần thể: mọi (clip, track, frame) có hình, không `outside`, kể cả frame nội suy: clip01 250 · clip02 125 · clip03 450 · clip04 472 · clip05 378 · clip06 209 · clip07 638 = 2.522.
- Chia: 9 shape/clip (đủ ở cả 7 clip, không cần điều chỉnh). Trong clip: mỗi lớp có mặt ≥ 1 shape, phần còn lại chia theo số track của lớp (largest remainder). Trong lớp: chọn track chưa lấy trước (xáo theo seed), tối đa 3 shape/track; frame: chia clip thành 3 phần (f1–17, f18–34, f35–50), ưu tiên phần có ít mẫu nhất, rồi frame ngẫu nhiên mà track có hình.
- Không dùng thông tin nhãn đúng/sai. Không lấy lại mẫu.
- Phân tầng theo người gán đạt gián tiếp qua clip (mỗi clip một người gán; clip05 là gold của An).
- Giới hạn: mẫu chùm (51/101 track), chưa đo false negative.

