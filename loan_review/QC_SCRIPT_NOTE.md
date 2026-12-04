# Ghi chú script QC (chạy lại 2026-12-04 trên XML v4_pending)

| Phiên bản | Nguồn | Kết quả chạy |
|---|---|---|
| `scripts/check_tracks.py` **mới** | origin/main commit `b286d69` (ba file `cvat_video.py`, `prelabel_video.py`, `check_tracks.py` + `configs/labels_v0.json`) | **Chạy được.** Lỗi lần trước (`ModuleNotFoundError: cvat_video`, `prelabel_video`) do chạy với cờ `python -I` (chặn import cùng thư mục) và chỉ giải nén 2 file; không phải lỗi script. Dependency thực tế chỉ là thư viện chuẩn (`prelabel_video` import `numpy` bên trong hàm, không cần ở lúc import). Không cài model/checkpoint. |
| `scripts/check_tracks.py` **cũ** | nhánh local, commit `af434b4` | Chạy được, kết quả ở `qc_old_*.txt` |
| `scripts_loan/check_guideline_v0.py` | local, commit e401198 (phần Loan) | LỖI=0 cả 3 clip |

Kết quả bản mới (`qc_new_*.txt`, lệnh: `python scripts/check_tracks.py --frames 50 <xml>`, chạy từ thư mục giải nén riêng):

| clip | QCV-21 | QCV-22 | QCV-23 | ghi chú |
|---|---|---|---|---|
| clip02_C07 | 0 | 20 [review] | 27 [review] | QCV-22 = lane 80/212 idx38–47 "image-center ordering" |
| clip05_N4 | **2 [major]** | 28 [review] | 186 [review] | QCV-21 = 211/213 "no visible shapes" (cả đời occluded=1); exit code 1; QCV-22 = 40/41 thứ tự tâm hình (24) + đổi thuộc tính đèn 204/23 (4) |
| clip06_N6 | 0 | 0 | 62 [review] | — |

Bản cũ: clip02 QCV-23×27, QCV-24×8; clip05 QCV-22×4, QCV-23×191, QCV-24×19; clip06 QCV-23×62, QCV-24×4 (cờ rà soát, chưa phải lỗi).

**Không báo PASS bản mới:** clip05 còn 2 cờ [major] chưa giải quyết (xung đột cách hiểu `occluded`), phân loại trong `warning_review.csv`. Cờ QCV-23 là "centroid nhảy" — quan sát với polygon drivable đổi hình theo xe là bình thường, không coi là lỗi.
**Acceptance (accept_geo.py / prelabel_acceptance.py): NOT VALIDATED** — chưa kiểm bằng đáp án đã biết nên không đưa số.
