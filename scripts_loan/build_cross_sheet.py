#!/usr/bin/env python3
"""Ghep danh sach mau chung (khong co ket qua) + ket qua QA cua Loan -> qc2_sheet_loan40.csv.
Ket qua nhap tay o day sau khi xem anh; script khong tinh gi tu nhan."""
import csv, hashlib, subprocess, sys
from pathlib import Path
SAMPLE = Path("loan_review/T6d_cross/sample_list_cross_seed20.csv")
OUT = Path("loan_review/T6d_cross/qc2_sheet_loan40.csv")
P, M, S, C, U = "PASS", "MAJOR", "SEVERE", "CHO_CR_DUYET", "CHUA_XAC_MINH"
CR1 = "CR-G03-01 (chờ coach)"
# sample_id: (ket_qua, ma, muc, phu_thuoc_CR, rule, loai_loi, ghi chu bang chung)
R = {
 "XQ-S001": (C, "QC1-07", "chính", CR1, "v0 hiệu lực: hình direct theo làn đang đi → hợp lệ; v1 (CR chờ duyệt): direct = cả đường cùng chiều", "shape",
   "T3 direct chỉ phủ làn phải (đến vạch đứt giữa); làn trái cùng chiều (xe tải phía trước) nằm ngoài. Theo v0 đúng; chỉ là lỗi nếu coach duyệt CR-G03-01. Không tính vào Major khi chưa duyệt."),
 "XQ-S002": (C, "QC1-07", "chính", CR1, "như S001", "shape", "f38: như S001, direct chỉ phủ làn phải."),
 "XQ-S003": (C, "QC1-07", "chính", CR1, "v0: alternative kề bên hợp lệ; v1 (CR chờ): alternative chỉ khi có vạch liền", "shape",
   "T4 alternative phủ làn trái, ngăn cách bằng vạch ĐỨT. Theo v0 hợp lệ; lỗi chỉ khi CR-G03-01 được duyệt."),
 "XQ-S004": (C, "QC1-07", "chính", CR1, "như S003", "shape", "f45: như S003; biên trên đi theo đáy thùng xe tải, chấp nhận."),
 "XQ-S005": (P, "", "", "", "v0 lane: polyline theo tâm vạch; QC1-04 ≤5 px", "shape", "T0 R1 dashed white: đo vuông góc ≈1-3,5 px (độ lệch ngang 3,9 px, vạch dốc ~65°); style/color/position khớp (chuyển R1→L1 ở f12→13 đúng lúc xe đổi làn)."),
 "XQ-S006": (P, "", "", "", "như S005", "shape", "T0 L1 dashed white f22: lệch ngang ≤4,2 px, đoạn vạch đứt thấy rõ."),
 "XQ-S007": (P, "", "", "", "như S005", "shape", "T1 R1 solid white f24: lệch ngang tối đa 9,1 px nhưng vạch dốc ~20° → lệch vuông góc ≈3 px (≤5)."),
 "XQ-S008": (P, "", "", "", "như S005", "shape", "T1 f27: lệch ngang tối đa 10,4 px ở đoạn xa nhất, vuông góc ≈3,5 px; trong ngưỡng."),
 "XQ-S009": (P, "", "", "", "như S005", "shape", "T2 L2 solid white f14: median lệch ngang 3,9 px, vạch dốc ~19° → vuông góc ≈1,3 px."),
 "XQ-S010": (P, "", "", "", "như S005", "shape", "T2 L2 f39: lệch ngang ≤5,9 px, vạch dốc nhỏ → vuông góc ≈2 px."),
 "XQ-S021": (M, "QC1-07", "chính", "", "v0 hiệu lực: 'Không khoét lỗ quanh xe khác'; hình phải ổn định giữa các frame (QCV-23)", "shape+track",
   "T1 direct f6: polygon co về dưới vạch dừng, mất toàn bộ mặt đường phía sau vạch (còn thấy ở f5, f7: rộng đến cuối đường) và vẫn khoét theo viền SUV bên trái. Tách khỏi CR-G03-01: lỗi giữa f5/f6/f7 không do xe chuyển động. Track T1 còn nhảy 155–259 px ở f16→17, f27→28 và khoét quanh xe/xe máy ở nhiều frame (QCV-23 mức nhẹ, ghi cấp track)."),
 "XQ-S022": (U, "", "", "", "v1 lane (CR-G03-02 chờ): chỉ vẽ khi vệt ≥20 px, thấy ≥3 frame liên tiếp", "shape",
   "T19 R1 solid f31: vệt trắng mờ lệch ngang 11 px nằm ngay sau đuôi SUV, giống vạch mòn/vạch sang đường; không xác định được là vạch làn hay vạch khác, và style/position không đủ bằng chứng. Giữ chưa xác minh."),
 "XQ-S023": (U, "", "", "", "như S022", "shape", "T23 R1 solid f50 (track 6 frame): chỉ còn mảnh vệt trắng ~10 px cạnh bánh xe trắng; không đủ bằng chứng để xác nhận vạch, style solid hay position R1. Giữ chưa xác minh."),
 "XQ-S024": (P, "", "", "", "v0 lane", "shape", "T24 R2 solid white f46: polyline nằm trên nét trắng dài ~120 px; nét thứ hai bên phải không thẳng hàng (không phải cùng vạch đứt). Track chỉ 2 frame, chấp nhận."),
 "XQ-S025": (S, "QC1-08", "nặng", "", "Phiếu QC1-08: color đúng màu đang sáng; nặng nếu sai màu đèn front", "shape+track",
   "T4 facing=front color=green f1: cả 3 bóng tối (tăng gamma 0,4 trên ảnh Drive, không có sắc xanh); f2 cũng tối. Không phải do phơi sáng: bóng đèn bên T6 cùng khung vẫn thấy mũi tên xanh sáng. Đúng mã QC1-08 'sai màu đèn front'. Sửa: color=off/unknown theo guideline, kiểm f2."),
 "XQ-S026": (P, "", "", "", "QC1-08", "shape", "T6 green f1: mũi tên xanh trái sáng rõ ở bóng dưới (tăng gamma); khớp nhãn. Box sát vỏ đèn."),
 "XQ-S027": (S, "QC1-08", "nặng", "", "Phiếu QC1-08: color đúng màu đang sáng; nặng nếu sai màu đèn front", "shape+track",
   "T14 facing=front color=red f29: bóng sáng trong khung là mũi tên TRÁI MÀU VÀNG (đỏ ở ô đếm giờ bên cạnh nằm ngoài khung); nhãn red sai tại f29. Cả track đặt red cố định trong khi mũi tên vàng nhấp nháy ở f29/f32/f44 và đỏ ở f20/f50 (QCV-22 cấp track). Cần Quân xem lại quy ước đèn mũi tên nhấp nháy."),
 "XQ-S028": (P, "", "", "", "QC1-08", "shape", "T15 color=unknown f22: đèn nhìn nghiêng/sau, không thấy bóng sáng; unknown hợp lý. Ghi chú ngoài mẫu: có đèn xanh nhỏ ở mép dưới-trái crop (ngoài mẫu) cần Quân xem có thiếu nhãn không."),
 "XQ-S029": (P, "", "", "", "v0 group (chỉ dẫn = vuông xanh, gồm bảng tên đường theo v1)", "shape", "T9 information f16: bảng xanh tên đường nhỏ trên tường, box sát biển."),
 "XQ-S030": (P, "", "", "", "v0 group", "shape", "T12 prohibitory f43: biển tròn đỏ cấm đi vào; box sát; biển phụ bên dưới có box riêng."),
 "XQ-S031": (P, "", "", "", "v0 drivable", "shape", "T0 direct f45 clip04: polygon phủ mặt đường làn đang đi, biên trái theo vỉa đỏ-trắng, không tràn vỉa hè. Nhảy lớn giữa f16→17 là do xe chuyển động nhanh (đã xem f15–f18)."),
 "XQ-S032": (P, "", "", "", "QC1-08", "shape", "T1 green f10: bóng xanh sáng ở bên phải khung; đổi red→green ở f3→f4 khớp ảnh (f3 đỏ, f4 xanh)."),
 "XQ-S033": (P, "", "", "", "QC1-08", "shape", "T9 green f48: bóng xanh phải sáng. LƯU Ý cấp track (không tính vào mẫu): T9 color=unknown ở f38–f40 dù bóng xanh đã sáng rõ, đổi green ở f41 (QCV-22), An đã được báo ở vòng 4."),
 "XQ-S034": (P, "", "", "", "QC1-10", "shape", "T4 information f28: bảng xanh lớn, box hơi rộng ~9 px bên trái do lá che; chấp nhận."),
 "XQ-S035": (P, "", "", "", "QC1-10", "shape", "T10 information f41: cụm bảng xanh nhỏ (~14×17 px), box phủ cụm; mờ nhưng chấp nhận."),
 "XQ-S036": (U, "QCV-24?", "", "", "Guideline chưa nói rõ biển bị cắt bởi mép khung có phải occluded", "shape",
   "T15 f16 (frame cuối của track): bảng tên đường đang ra khỏi khung bên phải, occluded=1 nhưng không có vật che; không có quy tắc đã duyệt cho biển bị cắt mép khung. Ca mơ hồ, chưa chốt mã."),
 "XQ-S037": (P, "", "", "", "QC1-10", "shape", "T16 prohibitory f2: biển tròn đỏ cấm; box sát; biển phụ có box riêng. Nhảy 402 px f1→f2 do xe tiến sát biển."),
 "XQ-S038": (P, "", "", "", "QC1-10", "shape", "T19 prohibitory f33: biển cấm rẽ; box sát."),
 "XQ-S039": (P, "", "", "", "QC1-10", "shape", "T21 prohibitory f18: biển cấm xe 3 bánh/xe thô sơ; box sát."),
 "XQ-S040": (P, "", "", "", "QC1-09", "shape", "T23 supplementary f1: biển phụ chữ đỏ trắng nằm dưới biển cấm, box riêng."),
 "XQ-S051": (C, "QC1-07", "chính", "CR-G03-01(d) (chờ coach)", "camera cố định: alternative cho nhánh rẽ chỉ có trong CR-G03-01", "shape",
   "T10 alternative f1: dải đa giác nằm ở phía phải, tĩnh suốt 50 frame; ý nghĩa 'alternative' khi camera đứng yên chưa có quy tắc đã duyệt. Không kết luận lỗi."),
 "XQ-S052": (M, "QC1-07", "chính", "", "v0 hiệu lực: 'Không khoét lỗ quanh xe khác'", "shape",
   "T11 direct f33: biên khoét quanh nhóm xe máy đỗ phía phải (xe + 2 người) nằm ngay trên mặt đường, vùng đó không thuộc direct cũng không thuộc alternative T10. Lỗi độc lập CR-G03-01."),
 "XQ-S053": (C, "QC1-07", "chính", "CR-G03-01(d) (chờ coach)", "như S051", "shape", "T12 alternative f50: mảnh nhỏ tĩnh ở bên trái, f1–f50 không đổi; ý nghĩa chưa có quy tắc đã duyệt. Không kết luận lỗi."),
 "XQ-S054": (P, "", "", "", "QC1-08", "shape", "T4 red f27: đèn đỏ sáng ở mép phải khung (sát mép). Ảnh mp4 xác nhận bóng đỏ sáng ở f1–f50 (có dao động độ sáng LED)."),
 "XQ-S055": (P, "", "", "", "QC1-08", "shape", "T5 green f4: bóng xanh sáng; box lệch ~3–4 px do đèn nghiêng, chấp nhận."),
 "XQ-S056": (P, "", "", "", "QC1-08", "shape", "T7 red f35: bóng đỏ trên sáng; box sát. Ghi chú: có hộp đèn đỏ thứ hai bên phải chưa thấy nhãn (ngoài mẫu)."),
 "XQ-S057": (P, "", "", "", "QC1-08", "shape", "T9 green f25: bóng xanh dưới sáng (ảnh mp4 xác nhận cả track; ảnh Drive nén nặng khó thấy)."),
 "XQ-S058": (P, "", "", "", "QC1-10", "shape", "T2 prohibitory f13: biển tròn xanh viền đỏ (cấm dừng/đỗ); box sát."),
 "XQ-S059": (M, "QCV-24", "chính", "", "Phiếu QCV-24: bị che thì dùng occluded; v0 §Bị che: bật occluded trên đúng các frame bị che", "shape+track",
   "T6 prohibitory f42: box đặt trên khuôn mặt người lái xe máy, biển bị che hoàn toàn nhưng occluded=0; f50 cũng bị SUV che, track không có frame occluded nào (ảnh mp4 f38 thấy biển, f42 và f50 bị che). Sửa: occluded=1 ở các frame bị che."),
 "XQ-S060": (M, "QC1-09", "chính", "", "v0 §group: chỉ dẫn = vuông xanh; chỉ dùng other khi chưa đủ bằng chứng; thấy rõ ở frame sau thì sửa cho cả track", "shape+track",
   "T8 f19: biển xanh vuông có người đi bộ trong tam giác (biển chỉ dẫn), nhìn rõ trên ảnh mp4 f13–f45, gán group=other. Cấp track: f49 bị người lái che hoàn toàn nhưng occluded=0 (QCV-24, ghi cấp track, không tính lại vào S060)."),
}
def git(*a): return subprocess.check_output(["git", *a], text=True).strip()
xml = {}
rows = list(csv.DictReader(SAMPLE.open(encoding="utf-8")))
for r in rows:
    f = r["xml_file"]
    if f not in xml:
        p = Path("cvat_export") / f
        xml[f] = (git("log", "-1", "--format=%h", "origin/main", "--", str(p)), hashlib.sha256(p.read_bytes()).hexdigest())
src = {"clip01_C01": "png nhóm E:/Day20_data/frames (khớp mp4)", "clip04_N2": "png nhóm E:/Day20_data/frames (khớp mp4)",
       "clip03_C03": "Drive frames_clip03_C03.zip (SHA-256 12281032…07fb)", "clip07_N5": "Drive frames_clip07_N5.zip (SHA-256 43a63d8f…7abe); chi tiết nhỏ đối chiếu thêm ảnh mp4"}
cols = ["sample_id", "clip", "xml_file", "annotator", "class", "track_id", "frame_1based", "kind", "attributes", "occluded",
        "ket_qua", "error_code", "severity", "phu_thuoc_CR", "rule_guideline", "loai_loi", "evidence_note", "anh_nguon",
        "checked_by", "xml_commit", "xml_sha256", "mau"]
n = 0
with OUT.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for r in rows:
        if r["reviewer"] != "Loan":
            continue
        k, code, sev, cr, rule, lvl, note = R[r["sample_id"]]
        w.writerow({**{c: r[c] for c in ("sample_id", "clip", "xml_file", "annotator", "class", "track_id", "frame_1based", "kind", "attributes", "occluded")},
                    "ket_qua": k, "error_code": code, "severity": sev, "phu_thuoc_CR": cr, "rule_guideline": rule, "loai_loi": lvl,
                    "evidence_note": note, "anh_nguon": src[r["clip"]], "checked_by": "Loan (xem ảnh gốc + overlay từng mẫu)",
                    "xml_commit": xml[r["xml_file"]][0], "xml_sha256": xml[r["xml_file"]][1][:16], "mau": "cross_seed20_xq"})
        n += 1
print("ghi", n, "dong", OUT)
