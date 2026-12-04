#!/usr/bin/env python3
"""
Day 20 - Loan: tao project + 3 task tren CVAT Local, import pre-label, kiem tra, backup.

Chi dung thu vien chuan cua Python (khong can pip install).
Dang nhap: (1) bien moi truong CVAT_TOKEN (API access token, Bearer), hoac
(2) file phien .cvat_session.json (tao bang:  python setup_day20.py --login-only),
hoac (3) hoi bang getpass. Mat khau KHONG in, KHONG luu; file phien chi chua token phien.

Cach chay (PowerShell, trong VS Code):
    python scripts_loan\\setup_day20.py --login-only    (1 lan, tu go mat khau)
    python scripts_loan\\setup_day20.py
Co the them:  --host http://localhost:8080   --zip "D:\\duong\\dan\\Day20_Loan.zip"

Script KHONG xoa, KHONG ghi de: gap task trung ten khong do chinh script tao thi dung lai.
"""
import argparse
import base64
import datetime
import getpass
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

DATA = Path(os.environ.get("D20_DATA", r"E:\Day20_data"))
PROJECT_NAME = "Day20_Loan"
# (ten task, ten clip, file pre-label)
TASKS = [
    ("clip05_N4_Loan", "clip05_N4", "team_clip05_N4_prelabel.xml"),
    ("clip02_C07", "clip02_C07", "team_clip02_C07_prelabel.xml"),
    ("clip06_N6", "clip06_N6", "team_clip06_N6_prelabel.xml"),
]
EXPECTED_TRACKS = {
    "clip05_N4": {"lane": 13, "drivable": 11, "traffic_light": 16, "traffic_sign": 31},
    "clip02_C07": {"lane": 16, "drivable": 15, "traffic_light": 2, "traffic_sign": 2},
    "clip06_N6": {"lane": 24, "drivable": 54, "traffic_light": 2, "traffic_sign": 9},
}
FRAMES = 50
SIZE = (1280, 720)

HOST = "http://localhost:8080"
AUTH = None


# ---------------------------------------------------------------- HTTP helpers
def die(msg):
    print("\n[DUNG] " + msg)
    sys.exit(1)


def call(method, path, body=None, ctype=None, ok=(200, 201, 202, 204), quiet=False, raw=False):
    url = HOST + path
    headers = {"Accept": "application/vnd.cvat+json"}
    if AUTH:
        headers["Authorization"] = AUTH
    data = None
    if body is not None:
        if isinstance(body, (dict, list)):
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        else:
            data = body
            headers["Content-Type"] = ctype or "application/octet-stream"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            status, text = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status, text = e.code, e.read().decode("utf-8", "replace")
    except urllib.error.URLError as e:
        die(f"Khong ket noi duoc {url}: {e.reason}")
    if raw:
        return status, text
    try:
        js = json.loads(text) if text.strip() else None
    except ValueError:
        js = text
    if status not in ok and not quiet:
        die(f"{method} {path} -> HTTP {status}\n{str(text)[:800]}")
    return status, js


def multipart(fields, files):
    b = "----day20" + uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for k, (fn, content, ct) in files.items():
        out.append(
            (f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{fn}"\r\n'
             f"Content-Type: {ct}\r\n\r\n").encode() + content + b"\r\n"
        )
    out.append(f"--{b}--\r\n".encode())
    return b"".join(out), f"multipart/form-data; boundary={b}"


def results(js):
    return js["results"] if isinstance(js, dict) and "results" in js else js


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- buoc 1: giai nen
def find_zip(arg):
    if arg:
        p = Path(arg)
        if p.exists():
            return p
        die(f"Khong thay file ZIP: {arg}")
    for d in (Path.home() / "Downloads", Path.home() / "Desktop", Path.cwd(), DATA):
        p = d / "Day20_Loan.zip"
        if p.exists():
            return p
    die("Khong tim thay Day20_Loan.zip trong Downloads/Desktop. Dung --zip <duong dan>.")


ALLOWED = {"clip02_C07.mp4", "clip05_N4.mp4", "clip06_N6.mp4", "labels_v0.json", "HUONG-DAN.md",
           "team_clip02_C07_prelabel.xml", "team_clip05_N4_prelabel.xml", "team_clip06_N6_prelabel.xml"}


def extract(zip_path):
    DATA.mkdir(parents=True, exist_ok=True)
    keep = DATA / "Day20_Loan.zip"
    if not keep.exists():
        shutil.copy2(zip_path, keep)
    target = DATA / "Day20_Loan"
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        for n in names:
            rel = Path(n)
            parts = rel.parts
            if parts and parts[0] == "Day20_Loan":
                parts = parts[1:]
            if not parts:
                continue
            if len(parts) != 1 or parts[0] not in ALLOWED or rel.is_absolute() or ".." in rel.parts:
                die(f"ZIP chua muc khong hop le/ngoai danh sach: {n!r}")
            dest = (target / parts[0]).resolve()
            if target.resolve() not in dest.parents:
                die(f"Duong dan thoat thu muc dich: {n!r}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            content = z.read(n)
            if dest.exists():
                if hashlib.sha256(content).hexdigest() != sha256(dest):
                    die(f"{dest} da ton tai va KHAC noi dung trong ZIP. Khong ghi de.")
                continue
            dest.write_bytes(content)
    print(f"[OK] Du lieu o {target}")
    return target


# ---------------------------------------------------------------- XML pre-label
def parse_xml(path):
    """Tra ve list track: {label, shapes:[{frame,outside,occluded,type,points,attrs}]}"""
    root = ET.parse(path).getroot()
    tracks = []
    for t in sorted(root.iter("track"), key=lambda x: int(x.get("id"))):
        shapes = []
        for s in t:
            if s.tag not in ("box", "polyline", "polygon"):
                continue
            if s.tag == "box":
                pts = [float(s.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")]
            else:
                pts = [float(v) for pt in s.get("points").split(";") for v in pt.split(",")]
            attrs = {a.get("name"): (a.text or "") for a in s.findall("attribute")}
            if s.get("keyframe") != "1":
                die(f"{path.name}: track {t.get('id')} frame {s.get('frame')} khong phai keyframe")
            shapes.append({
                "frame": int(s.get("frame")),
                "outside": s.get("outside") == "1",
                "occluded": s.get("occluded") == "1",
                "type": {"box": "rectangle"}.get(s.tag, s.tag),
                "points": pts,
                "attrs": attrs,
            })
        tattrs = {a.get("name"): (a.text or "") for a in t.findall("attribute")}  # thuoc tinh bat bien (cap track)
        tracks.append({"id": int(t.get("id")), "label": t.get("label"), "shapes": shapes,
                       "tattrs": tattrs, "source": t.get("source")})
    return tracks


def count_by_label(tracks):
    c = {}
    for t in tracks:
        c[t["label"]] = c.get(t["label"], 0) + 1
    return c


# ---------------------------------------------------------------- CVAT
SESSION = DATA / ".cvat_session.json"   # chi chua token phien, nam ngoai repo


def login(login_only=False):
    """Uu tien: CVAT_TOKEN (Bearer) -> file phien -> hoi getpass. Khong bao gio in/luu mat khau."""
    global AUTH
    tok = os.environ.get("CVAT_TOKEN")
    if tok and not login_only:
        AUTH = "Bearer " + tok
    elif SESSION.exists() and not login_only:
        d = json.loads(SESSION.read_text())
        if d.get("host") != HOST:
            die("File phien thuoc host khac.")
        AUTH = "Token " + d["key"]
    else:
        if not sys.stdin.isatty():
            die("Chua dang nhap va khong co terminal tuong tac. Chay trong terminal cua ban:\n"
                "    python scripts_loan\\setup_day20.py --login-only")
        try:
            user = input("Ten dang nhap CVAT: ").strip()
            pw = getpass.getpass("Mat khau CVAT (khong hien khi go): ")
        except EOFError:
            die("Khong co terminal tuong tac. Chay trong terminal cua ban:  python scripts_loan/setup_day20.py --login-only")
        st, js = call("POST", "/api/auth/login", {"username": user, "password": pw}, quiet=True)
        pw = None
        if st != 200 or not isinstance(js, dict) or not js.get("key"):
            die("Dang nhap that bai. Khong co gi bi thay doi.")
        AUTH = "Token " + js["key"]
        DATA.mkdir(parents=True, exist_ok=True)
        SESSION.write_text(json.dumps({"host": HOST, "key": js["key"]}))
    st, me = call("GET", "/api/users/self", quiet=True)
    if st != 200:
        die("Token/phien khong hop le (het han?). Chay lai:  python scripts_loan\\setup_day20.py --login-only")
    print(f"[OK] Dang nhap: {me.get('username')} (id {me.get('id')})")
    return me


def wait_task_ready(tid, rq_id=None, timeout=420):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if rq_id:
            st, js = call("GET", f"/api/requests/{rq_id}", quiet=True)
            if st == 200 and isinstance(js, dict) and (js.get("status") or "").lower() == "failed":
                die(f"Upload du lieu task {tid} that bai: {js.get('message')}")
        st, js = call("GET", f"/api/tasks/{tid}")
        if js.get("size", 0) >= 1 and js.get("jobs", {}).get("count", 0) >= 1:
            return js
        time.sleep(2)
    die(f"Task {tid}: qua {timeout}s van chua xu ly xong video.")


def wait_request(rq_id, what, timeout=300):
    """Tra ve 'finished' / 'unknown' (404: het han, PHAI xac minh bang cach doc lai server)."""
    if not rq_id:
        return "unknown"
    t0 = time.time()
    while time.time() - t0 < timeout:
        st, js = call("GET", f"/api/requests/{rq_id}", quiet=True)
        if st == 404:
            return "unknown"
        s = (js.get("status") or "").lower() if isinstance(js, dict) else ""
        if s == "finished":
            return "finished"
        if s == "failed":
            die(f"{what} that bai: {js.get('message')}")
        time.sleep(2)
    die(f"{what}: qua {timeout}s khong xong.")


def upload_video(tid, video):
    body, ct = multipart(
        {"image_quality": "90", "use_zip_chunks": "false", "use_cache": "true",
         "sorting_method": "lexicographical"},
        {"client_files[0]": (video.name, video.read_bytes(), "video/mp4")})
    st, js = call("POST", f"/api/tasks/{tid}/data/", body, ct)
    return js.get("rq_id") if isinstance(js, dict) else None


def sig_tracks(tracks):
    """Chu ky hinh hoc + thuoc tinh hieu luc cua moi track (de so khop khong dua vao class+frame dau)."""
    out = []
    for t in tracks:
        geo = tuple((sh["frame"], sh["outside"], sh["occluded"], sh["type"],
                     tuple(round(v, 2) for v in sh["points"])) for sh in sorted(t["shapes"], key=lambda x: x["frame"]))
        out.append((t["label"], geo, t))
    return out


def compare(want, got):
    """Tra ve (so track khop hinh hoc, danh sach loi, danh sach thuoc tinh CVAT tu them)."""
    from collections import defaultdict
    gg = defaultdict(list)
    for lab, geo, t in sig_tracks(got):
        gg[(lab, geo)].append(t)
    problems, added, matched = [], defaultdict(int), 0
    for lab, geo, w in sig_tracks(want):
        cands = gg.get((lab, geo))
        if not cands:
            problems.append(f"XML track {w['id']} ({lab}) khong co track API trung hinh hoc/frame/outside/occluded")
            continue
        # chon ung vien co thuoc tinh khop nhat
        def miss(g):
            m = 0
            for k, v in w["tattrs"].items():
                if g["tattrs"].get(k) != v:
                    m += 1
            for sh_w, sh_g in zip(sorted(w["shapes"], key=lambda x: x["frame"]), sorted(g["shapes"], key=lambda x: x["frame"])):
                for k, v in sh_w["attrs"].items():
                    if sh_g["attrs"].get(k) != v:
                        m += 1
            return m
        best = min(cands, key=miss)
        cands.remove(best)
        matched += 1
        if miss(best):
            problems.append(f"XML track {w['id']} ({lab}): thieu/lech {miss(best)} gia tri thuoc tinh so voi XML")
        for k in best["tattrs"]:
            if k not in w["tattrs"]:
                added[f"{lab}.{k} (cap track)"] += 1
        for sh_g in best["shapes"]:
            for k in sh_g["attrs"]:
                if not any(k in sw["attrs"] for sw in w["shapes"]):
                    added[f"{lab}.{k} (cap shape)"] += 1
    extra = sum(len(v) for v in gg.values())
    if extra:
        problems.append(f"{extra} track API khong co track XML tuong ung")
    return matched, problems, dict(added)


def get_labels(**params):
    q = urllib.parse.urlencode({**params, "page_size": 100})
    st, js = call("GET", f"/api/labels?{q}")
    return results(js)


def api_tracks_from(ann, lab):
    attr_name = {a["id"]: a["name"] for l in lab.values() for a in l["attributes"]}
    out = []
    for t in sorted(ann["tracks"], key=lambda x: x["id"]):
        shapes = []
        for s in sorted(t["shapes"], key=lambda x: x["frame"]):
            shapes.append({"frame": s["frame"], "outside": s["outside"], "occluded": s["occluded"],
                           "type": s["type"], "points": s["points"],
                           "attrs": {attr_name[a["spec_id"]]: a["value"] for a in s.get("attributes", [])}})
        out.append({"id": t["id"], "label": lab[t["label_id"]]["name"], "shapes": shapes, "source": t.get("source"),
                    "tattrs": {attr_name[a["spec_id"]]: a["value"] for a in t.get("attributes", [])}})
    return out


def main():
    global HOST
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=HOST)
    ap.add_argument("--zip", default=None)
    ap.add_argument("--login-only", action="store_true", help="chi dang nhap va luu token phien")
    args = ap.parse_args()
    HOST = args.host.rstrip("/")

    if args.login_only:
        st, about = call("GET", "/api/server/about")
        login(login_only=True)
        print("[OK] Da luu token phien (khong chua mat khau). Quay lai chat de Claude tiep tuc.")
        return

    base = extract(find_zip(args.zip))
    labels = json.loads((base / "labels_v0.json").read_text(encoding="utf-8"))
    names = [l["name"] for l in labels]
    if names != ["lane", "drivable", "traffic_light", "traffic_sign"]:
        die(f"labels_v0.json co lop khac mong doi: {names}")

    xml_tracks = {}
    for tname, clip, xml in TASKS:
        tr = parse_xml(base / xml)
        c = count_by_label(tr)
        if c != EXPECTED_TRACKS[clip]:
            die(f"{xml}: so track {c} khac baseline {EXPECTED_TRACKS[clip]}")
        xml_tracks[clip] = tr
    print("[OK] 3 XML pre-label khop baseline: 71 + 35 + 89 = 195 track")

    st, about = call("GET", "/api/server/about")
    print(f"[OK] CVAT {about.get('version')} tai {HOST}")
    me = login()

    state_file = DATA / "state.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    if state and (state.get("host") != HOST or state.get("user_id") != me["id"]):
        die("state.json thuoc server/tai khoan khac. Khong dung; kiem tra thu cong.")
    state["host"], state["user_id"] = HOST, me["id"]

    def save():
        state_file.write_text(json.dumps(state, indent=2))

    # --- project
    st, js = call("GET", "/api/projects?" + urllib.parse.urlencode({"search": PROJECT_NAME, "page_size": 50}))
    existing = [p for p in results(js) if p["name"] == PROJECT_NAME]
    if existing:
        pid = existing[0]["id"]
        if state.get("project_id") != pid:
            die(f"Da co project '{PROJECT_NAME}' (id {pid}) khong phai do script nay tao (state: {state.get('project_id')}).")
        if (existing[0].get("owner") or {}).get("id") != me["id"]:
            die("Project khong thuoc tai khoan dang dang nhap.")
        print(f"[OK] Dung lai project {PROJECT_NAME} id {pid}")
    else:
        st, p = call("POST", "/api/projects", {"name": PROJECT_NAME, "labels": labels})
        pid = p["id"]
        state["project_id"] = pid
        save()
        print(f"[OK] Tao project {PROJECT_NAME} id {pid}")

    got = get_labels(project_id=pid)
    for want in labels:
        g = [x for x in got if x["name"] == want["name"]]
        if not g:
            die(f"Project thieu lop {want['name']}")
        g = g[0]
        if g["type"] != want["type"]:
            die(f"Lop {want['name']}: type {g['type']} != {want['type']}")
        if len(g["attributes"]) != len(want["attributes"]):
            die(f"Lop {want['name']}: so thuoc tinh khac labels_v0.json")
        for wa in want["attributes"]:
            ga = [a for a in g["attributes"] if a["name"] == wa["name"]]
            if not ga or ga[0]["mutable"] != wa["mutable"] or ga[0]["values"] != wa["values"] \
                    or ga[0]["default_value"] != wa["default_value"]:
                die(f"Thuoc tinh {want['name']}.{wa['name']} khac labels_v0.json")
    print("[OK] Schema project khop labels_v0.json (4 lop, du thuoc tinh)")

    bk = DATA / "backup_prelabel"
    bk.mkdir(parents=True, exist_ok=True)
    summary = []
    for tname, clip, xml in TASKS:
        print(f"\n=== {tname} ===")
        video = base / f"{clip}.mp4"
        tid = state.get("tasks", {}).get(tname)
        if tid is None:
            st, js = call("GET", "/api/tasks?" + urllib.parse.urlencode({"search": tname, "page_size": 50}))
            clash = [t for t in results(js) if t["name"] == tname]
            if clash:
                die(f"Da co task ten '{tname}' (id {[t['id'] for t in clash]}) khong do script nay tao. "
                    f"Khong upload de; kiem tra truoc.")
            st, t = call("POST", "/api/tasks", {"name": tname, "project_id": pid})
            tid = t["id"]
            state.setdefault("tasks", {})[tname] = tid
            save()
            print(f"[OK] Tao task {tname} id {tid}")
        # xac minh task trong state dung project/ten/chu so huu
        st, task = call("GET", f"/api/tasks/{tid}", quiet=True)
        if st != 200:
            die(f"Task id {tid} trong state.json khong ton tai tren server (HTTP {st}).")
        if task.get("project_id") != pid or task.get("name") != tname or (task.get("owner") or {}).get("id") != me["id"]:
            die(f"Task id {tid} khong khop project/ten/chu so huu -> khong dung.")
        if not task.get("data"):  # tao task roi nhung chua co du lieu: upload (an toan, resume)
            print("[..] Task chua co video, upload...")
            rq = upload_video(tid, video)
            task = wait_task_ready(tid, rq)
        else:
            if task.get("size", 0) < 1:
                task = wait_task_ready(tid)
            print(f"[OK] Dung lai task id {tid}")

        st, task = call("GET", f"/api/tasks/{tid}")
        st, jobs = call("GET", f"/api/jobs?task_id={tid}&page_size=50")
        jobs = results(jobs)
        st, data_meta = call("GET", f"/api/tasks/{tid}/data/meta")
        frames = data_meta.get("frames", [])
        w, h = (frames[0]["width"], frames[0]["height"]) if frames else (None, None)
        problems = []
        if task["size"] != FRAMES:
            problems.append(f"so frame {task['size']} != {FRAMES}")
        if (w, h) != SIZE:
            problems.append(f"do phan giai {w}x{h} != {SIZE[0]}x{SIZE[1]}")
        if len(jobs) != 1:
            problems.append(f"co {len(jobs)} job (mong doi 1)")
        if data_meta.get("frame_filter") not in (None, "", "step=1"):
            problems.append(f"frame_filter = {data_meta.get('frame_filter')}")
        if (data_meta.get("start_frame"), data_meta.get("stop_frame")) != (0, FRAMES - 1):
            problems.append(f"start/stop = {data_meta.get('start_frame')}/{data_meta.get('stop_frame')}")
        if problems:
            die(f"Task {tname} (id {tid}) sai cau hinh: " + "; ".join(problems))
        jid = jobs[0]["id"]

        st, ann = call("GET", f"/api/tasks/{tid}/annotations/")
        fresh_import = False
        if ann["tracks"] or ann["shapes"] or ann["tags"]:
            print(f"[OK] Task da co annotation ({len(ann['tracks'])} track), KHONG import lai")
        else:
            if state.get("import_started", {}).get(tname):
                print("[!] Lan truoc da bat dau import nhung server chua co annotation: import lai.")
            xml_path = base / xml
            body, ct = multipart({}, {"annotation_file": (xml_path.name, xml_path.read_bytes(), "text/xml")})
            state.setdefault("import_started", {})[tname] = datetime.datetime.now().isoformat(timespec="seconds")
            save()
            st, js = call("POST", f"/api/tasks/{tid}/annotations/?" +
                          urllib.parse.urlencode({"format": "CVAT 1.1"}), body, ct)
            rq = js.get("rq_id") if isinstance(js, dict) else None
            rs = wait_request(rq, "Import annotation")
            for _ in range(60):  # xac minh bang du lieu that tren server, khong tin status
                st, ann = call("GET", f"/api/tasks/{tid}/annotations/")
                if len(ann["tracks"]) >= len(xml_tracks[clip]):
                    break
                time.sleep(2)
            else:
                die(f"Import {tname}: request={rs}, server chi co {len(ann['tracks'])}/{len(xml_tracks[clip])} track.")
            fresh_import = True

        lab = {l["id"]: l for l in get_labels(task_id=tid)}
        api_t = api_tracks_from(ann, lab)
        got_counts = count_by_label(api_t)
        matched, probs, added = compare(xml_tracks[clip], api_t)
        diffs = []
        if got_counts != EXPECTED_TRACKS[clip]:
            diffs.append(f"so track theo lop: {got_counts} != {EXPECTED_TRACKS[clip]}")
        diffs += probs[:10]
        status = "KHOP" if not diffs else "LECH: " + "; ".join(diffs)
        print(f"[{'OK' if not diffs else 'CANH BAO'}] {len(api_t)} track, khop hinh hoc {matched}/{len(xml_tracks[clip])} -> {status}")
        if added:
            print(f"     Thuoc tinh CVAT tu them (khong co trong XML goc): {added}")

        # backup baseline: khong bao gio ghi de
        snaps = sorted(bk.glob(f"{tname}_task{tid}_after_import_*.json"))
        if snaps:
            snap = snaps[0]
        else:
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            snap = bk / f"{tname}_task{tid}_after_import_{stamp}.json"
            snap.write_text(json.dumps(ann, ensure_ascii=False), encoding="utf-8")
        orig = bk / xml
        if not orig.exists():
            shutil.copy2(base / xml, orig)
        summary.append({
            "task_name": tname, "task_id": tid, "job_id": jid, "frames": task["size"],
            "resolution": f"{w}x{h}", "tracks_now": len(api_t), "by_label": got_counts,
            "matched_geometry": matched, "cvat_added_attrs": added, "xml": xml,
            "xml_sha256": sha256(base / xml), "snapshot": snap.name, "check": status,
            "fresh_import_this_run": fresh_import,
            "time": datetime.datetime.now().isoformat(timespec="seconds"),
            "task_url": f"{HOST}/tasks/{tid}", "job_url": f"{HOST}/tasks/{tid}/jobs/{jid}",
        })

    out = bk / "summary.json"
    if out.exists():  # khong ghi de summary cu (baseline)
        out = bk / f"summary_rerun_{datetime.datetime.now():%Y%m%d_%H%M%S}.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    log = bk / "BACKUP_LOG.md"
    if not log.exists():
        lines = [f"# Backup pre-label Day 20 - Loan ({datetime.datetime.now():%Y-%m-%d %H:%M})", "",
                 f"CVAT {about.get('version')} - project {PROJECT_NAME} id {pid}", "",
                 "| Task | Task ID | Job ID | Frame | Track | XML sha256 | Kiem tra |", "|---|---|---|---|---|---|---|"]
        for x in summary:
            lines.append(f"| {x['task_name']} | {x['task_id']} | {x['job_id']} | {x['frames']} | "
                         f"{x['tracks_now']} | {x['xml_sha256'][:16]}... | {x['check']} |")
        log.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n================ KET QUA ================")
    for x in summary:
        print(f"{x['task_name']}: task {x['task_id']} / job {x['job_id']} / {x['frames']} frame / "
              f"{x['tracks_now']} track -> {x['check']}\n   {x['job_url']}")
    print(f"\nBackup: {bk}  ({out.name})")


if __name__ == "__main__":
    main()
