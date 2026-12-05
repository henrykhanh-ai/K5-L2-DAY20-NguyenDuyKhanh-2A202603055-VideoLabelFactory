#!/usr/bin/env python3
"""Gop 40 shape cua Loan (qc2_sheet_loan40.csv) + 20 shape cua An (triage/qc2_sheet_An_clip02_clip06.csv, giu nguyen noi dung cua An)
-> qc2_sheet.csv (60 dong) va tinh thong ke truc tiep tu CSV. Khong sua ket qua cua An; chi chuan hoa tu vung o cot ket_qua/severity
(goc luu o ket_qua_goc/severity_goc)."""
import csv, hashlib, collections, subprocess
from pathlib import Path
L = Path("loan_review/T6d_cross/qc2_sheet_loan40.csv"); A = Path("triage/qc2_sheet_An_clip02_clip06.csv")
OUT = Path("loan_review/T6d_cross/qc2_sheet_cross60.csv")
XML = {"clip02_C07": "team_clip02_C07_Loan.xml", "clip06_N6": "team_clip06_N6_Loan_v1guideline.xml"}
ANN = {"clip02_C07": "Loan", "clip06_N6": "Loan"}
KQ = {"PASS": "PASS", "LOI": None, "CHUA_XAC_MINH": "CHUA_XAC_MINH"}
SEV = {"none": "", "minor": "nhẹ", "major": "chính", "critical": "nặng", "unverified": ""}
cols = ["sample_id", "reviewer", "annotator", "clip", "xml_file", "xml_commit", "xml_sha256", "class", "track_id", "frame_1based", "kind",
        "attributes", "occluded", "ket_qua", "ket_qua_goc", "error_code", "severity", "severity_goc", "phu_thuoc_CR", "rule_guideline",
        "loai_loi", "evidence_note", "anh_nguon", "checked_by", "mau", "phuong_phap_mau"]
rows = []
for r in csv.DictReader(L.open(encoding="utf-8-sig")):
    rows.append({**{c: r.get(c, "") for c in cols}, "reviewer": "Loan", "ket_qua_goc": r["ket_qua"], "severity_goc": r["severity"],
                 "phuong_phap_mau": "bàn giao Loan (sample_lot_qa.py, seed 20)"})
for r in csv.DictReader(A.open(encoding="utf-8-sig")):
    k = r["ket_qua"]; sev = r["severity"]
    kq = KQ[k] or {"minor": "MINOR", "major": "MAJOR", "critical": "SEVERE"}[sev]
    p = Path("cvat_export") / XML[r["clip"]]
    rows.append({"sample_id": r["sample_id"], "reviewer": "An", "annotator": ANN[r["clip"]], "clip": r["clip"], "xml_file": XML[r["clip"]],
                 "xml_commit": r["xml_commit"], "xml_sha256": hashlib.sha256(p.read_bytes()).hexdigest()[:16], "class": r["class"],
                 "track_id": r["track_id"], "frame_1based": r["frame_1based"], "kind": r["kind"], "attributes": r["attributes"],
                 "occluded": r["occluded"], "ket_qua": kq, "ket_qua_goc": k, "error_code": r["error_code"], "severity": SEV[sev],
                 "severity_goc": sev, "phu_thuoc_CR": "", "rule_guideline": r["rule_guideline_v1"], "loai_loi": "shape",
                 "evidence_note": r["evidence_note"], "anh_nguon": r["anh_goc"], "checked_by": r["checked_by"], "mau": r["mau"],
                 "phuong_phap_mau": "An (random.seed(20) từng clip, luân phiên lớp; triage/QA_cheo_An.md)"})
with OUT.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
n = len(rows); ids = [r["sample_id"] for r in rows]
c = collections.Counter(r["ket_qua"] for r in rows)
print("tong", n, "id trung", n - len(set(ids)), "clip", sorted({r["clip"] for r in rows}), "co clip05", any("clip05" in r["clip"] for r in rows))
print("tu QA clip cua minh:", [r["sample_id"] for r in rows if r["reviewer"] == r["annotator"]])
print(dict(c))
for k in ("PASS", "MINOR", "MAJOR", "SEVERE", "CHO_CR_DUYET", "CHUA_XAC_MINH"):
    print(f"{k}: {c.get(k,0)} = {100*c.get(k,0)/n:.2f}%")
print("theo reviewer:", {rv: dict(collections.Counter(r["ket_qua"] for r in rows if r["reviewer"] == rv)) for rv in ("Loan", "An")})
print("theo annotator:", {a: dict(collections.Counter(r["ket_qua"] for r in rows if r["annotator"] == a)) for a in sorted({r["annotator"] for r in rows})})
print("theo clip:", {cl: dict(collections.Counter(r["ket_qua"] for r in rows if r["clip"] == cl)) for cl in sorted({r["clip"] for r in rows})})
print("xml commit:", sorted({(r["xml_file"], r["xml_commit"]) for r in rows}))
