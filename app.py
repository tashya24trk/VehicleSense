"""VehicleSense v2: Flask backend with YOLOv8 detection, tracking, line counting, video jobs and optional MobileNetV2 comparison."""
import base64, csv, io, json, os, tempfile, threading, time, uuid

import cv2
import numpy as np
import torch
from flask import Flask, jsonify, request, send_file, send_from_directory
from ultralytics import YOLO

YOLO_PATH = os.environ.get("YOLO_MODEL", "vehiclesense_yolov8.pt")   # your fine-tuned weights
CLS_PATH = os.environ.get("MODEL_PATH", "vehiclesense_best.keras")   # optional MobileNetV2 (comparison only)
DEVICE = os.environ.get("DEVICE") or ("cuda:0" if torch.cuda.is_available() else "cpu")
GPU = DEVICE != "cpu"
DEFAULT_IMGSZ = int(os.environ.get("IMGSZ", 640 if GPU else 480))
CLASSES = ["bus", "car", "motor"]
ALIAS = {"bus": "bus", "car": "car", "motor": "motor", "motorcycle": "motor"}  # COCO fallback uses "motorcycle"
COLORS = {"bus": (127, 165, 47), "car": (40, 150, 224), "motor": (230, 110, 70)}  # BGR
WORK = os.path.join(tempfile.gettempdir(), "vehiclesense"); os.makedirs(WORK, exist_ok=True)

FINETUNED = os.path.exists(YOLO_PATH)
model = YOLO(YOLO_PATH if FINETUNED else "yolov8n.pt")  # falls back to COCO until your weights exist
NAMES = {i: ALIAS[n] for i, n in model.names.items() if n in ALIAS}
LOCK = threading.Lock()
app = Flask(__name__, static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024


def reset_tracker():
    with LOCK:
        model.predictor = None  # forces a fresh ByteTrack on the next track() call


def run(img, conf, iou, imgsz, allowed, track):
    ids = [i for i, n in NAMES.items() if n in allowed]
    if not ids:
        return []
    kw = dict(conf=conf, iou=iou, imgsz=imgsz, classes=ids, device=DEVICE, half=GPU, verbose=False)
    with LOCK:
        r = (model.track(img, persist=True, tracker="bytetrack.yaml", **kw) if track else model.predict(img, **kw))[0]
    b = r.boxes
    if b is None or len(b) == 0:
        return []
    tid = b.id.cpu().numpy().astype(int) if b.id is not None else [None] * len(b)
    return [dict(box=[float(v) for v in p], conf=round(float(c), 3), cls=NAMES[int(k)], id=None if t is None else int(t))
            for p, c, k, t in zip(b.xyxy.cpu().numpy(), b.conf.cpu().numpy(), b.cls.cpu().numpy(), tid)]


def count(dets):
    o = dict.fromkeys(CLASSES, 0)
    for d in dets:
        o[d["cls"]] += 1
    return o


class Counter:
    """Unique vehicles per class (by track id) and virtual-line crossings (normalized line x1,y1,x2,y2)."""
    def __init__(s, line=None):
        s.line, s.seen, s.side, s.events = line, {}, {}, []
        s.cross = {"in": dict.fromkeys(CLASSES, 0), "out": dict.fromkeys(CLASSES, 0)}

    def update(s, dets, W, H, t):
        for d in dets:
            if d["id"] is None:
                continue
            s.seen[d["id"]] = d["cls"]
            if not s.line:
                continue
            x1, y1, x2, y2 = d["box"]; cx, cy = (x1 + x2) / 2 / W, (y1 + y2) / 2 / H
            ax, ay, bx, by = s.line
            sd = 1 if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0 else -1
            p = s.side.get(d["id"])
            if p is not None and p != sd:
                k = "in" if sd > 0 else "out"
                s.cross[k][d["cls"]] += 1
                s.events.append(dict(t=round(t, 2), id=d["id"], cls=d["cls"], dir=k))
            s.side[d["id"]] = sd

    def totals(s):
        o = dict.fromkeys(CLASSES, 0)
        for c in s.seen.values():
            o[c] += 1
        return o



def annotate(img, dets, c=None, labels=True):
    H, W = img.shape[:2]

    # Adaptive rendering scale
    scale = min(W / 1280, H / 720)
    scale = max(0.55, min(scale, 1.25))

    thickness = max(1, round(2 * scale))
    font_scale = 0.55 * scale
    padding = max(3, round(5 * scale))

    placed_labels = []

    def overlaps(a, b):
        return not (
            a[2] <= b[0] or
            a[0] >= b[2] or
            a[3] <= b[1] or
            a[1] >= b[3]
        )

    for d in dets:
        x1, y1, x2, y2 = map(int, d["box"])
        col = COLORS[d["cls"]]

        # Draw bounding box
        cv2.rectangle(
            img,
            (x1, y1),
            (x2, y2),
            col,
            thickness
        )

        if not labels:
            continue

        # Build label
        label = (
            d["cls"]
            + (f' #{d["id"]}' if d["id"] is not None else "")
            + f' {d["conf"]:.2f}'
        )

        (tw, th), baseline = cv2.getTextSize(
            label,
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            thickness
        )

        label_w = tw + padding * 2
        label_h = th + baseline + padding * 2

        # Candidate positions: above, below, inside
        candidates = [
            (x1, y1 - label_h),
            (x1, y2),
            (x1, y1)
        ]

        selected = None

        for lx, ly in candidates:
            lx = max(0, min(lx, W - label_w))
            ly = max(0, min(ly, H - label_h))

            rect = (
                lx,
                ly,
                lx + label_w,
                ly + label_h
            )

            if not any(overlaps(rect, old) for old in placed_labels):
                selected = rect
                break

        # Fallback if all positions overlap
        if selected is None:
            lx = max(0, min(x1, W - label_w))
            ly = max(0, min(y1, H - label_h))

            selected = (
                lx,
                ly,
                lx + label_w,
                ly + label_h
            )

        placed_labels.append(selected)

        lx, ly, rx, ry = selected

        # Draw label background
        cv2.rectangle(
            img,
            (lx, ly),
            (rx, ry),
            col,
            -1
        )

        # Draw label text
        cv2.putText(
            img,
            label,
            (lx + padding, ly + th + padding),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            (255, 255, 255),
            thickness,
            cv2.LINE_AA
        )

    # Virtual line and tracking HUD
    if c:
        if c.line:
            a, b = c.line[:2], c.line[2:]

            cv2.line(
                img,
                (int(a[0] * W), int(a[1] * H)),
                (int(b[0] * W), int(b[1] * H)),
                (0, 220, 255),
                thickness
            )

        hud = "  ".join(
            f"{k}:{v}" for k, v in c.totals().items()
        )

        cv2.putText(
            img,
            hud,
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            (0, 0, 0),
            thickness * 3,
            cv2.LINE_AA
        )

        cv2.putText(
            img,
            hud,
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            (255, 255, 255),
            thickness,
            cv2.LINE_AA
        )

    return img



def params():
    f = request.form
    allowed = [c for c in f.get("classes", ",".join(CLASSES)).split(",") if c in CLASSES]
    line = json.loads(f["line"]) if f.get("line") else None
    return dict(conf=float(f.get("conf", .35)), iou=float(f.get("iou", .5)),
                imgsz=int(f.get("imgsz", DEFAULT_IMGSZ)), allowed=allowed), line


def decode(data):
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)


_clf = None
def classifier(img):
    """Optional MobileNetV2 whole-image classification, used only for the comparison card."""
    global _clf
    if not os.path.exists(CLS_PATH):
        return {"error": "missing"}
    try:
        if _clf is None:
            import tensorflow as tf
            from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
            _clf = (tf.keras.models.load_model(CLS_PATH), preprocess_input)
        m, pp = _clf
        t0 = time.time()
        x = pp(np.expand_dims(cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (224, 224)).astype("float32"), 0))
        p = m.predict(x, verbose=0)[0]; i = int(p.argmax())
        return dict(label=CLASSES[i], confidence=round(float(p[i]), 4), ms=round((time.time() - t0) * 1000),
                    scores={c: round(float(v), 4) for c, v in zip(CLASSES, p)})
    except Exception as e:
        return {"error": str(e)}


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="The file is too large. Maximum size is 200 MB."), 413


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.get("/api/health")
def health():
    return jsonify(ok=True, classes=CLASSES, device=DEVICE, gpu=torch.cuda.get_device_name(0) if GPU else None,
                   finetuned=FINETUNED, weights=YOLO_PATH if FINETUNED else "yolov8n.pt (COCO)", imgsz=DEFAULT_IMGSZ,
                   compare=os.path.exists(CLS_PATH))


@app.post("/api/image")
def api_image():
    f = request.files.get("image")
    img = decode(f.read()) if f else None
    if img is None:
        return jsonify(error="The file is not a valid image."), 400
    p, _ = params(); t0 = time.time()
    dets = run(img, track=False, **p); ms = round((time.time() - t0) * 1000)
    ok, buf = cv2.imencode(".jpg", annotate(img.copy(), dets), [cv2.IMWRITE_JPEG_QUALITY, 90])
    cmp = classifier(img) if request.form.get("compare") == "1" else None
    return jsonify(image="data:image/jpeg;base64," + base64.b64encode(buf).decode(), dets=dets,
                   current=count(dets), ms=ms, compare=cmp)


SESS = {}
@app.post("/api/live")
def api_live():
    img = decode(request.files["image"].read()) if "image" in request.files else None
    if img is None:
        return jsonify(error="Bad frame."), 400
    sid = request.form.get("sid", "x"); p, line = params()
    if sid not in SESS or request.form.get("reset") == "1":
        SESS.clear(); reset_tracker(); SESS[sid] = Counter(); SESS[sid].t0 = time.time()
    c = SESS[sid]; c.line = line; H, W = img.shape[:2]; t0 = time.time()
    dets = run(img, track=True, **p); c.update(dets, W, H, t0 - c.t0)
    for d in dets:
        x1, y1, x2, y2 = d["box"]; d["box"] = [x1 / W, y1 / H, x2 / W, y2 / H]
    return jsonify(dets=dets, current=count(dets), total=c.totals(), cross=c.cross, events=c.events[-50:],
                   ms=round((time.time() - t0) * 1000))


JOBS = {}
def process(jid, path, p, line, stride):
    job = JOBS[jid]
    processing_started = time.perf_counter()
    try:
        cap = cv2.VideoCapture(path); fps = cap.get(5) or 25
        W, H, N = int(cap.get(3)), int(cap.get(4)), int(cap.get(7))
        out = os.path.join(WORK, jid + "_out.mp4"); vw = None
        for cc in ("avc1", "mp4v"):  # avc1 plays in browsers; mp4v is the fallback
            vw = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*cc), fps / stride, (W, H))
            if vw.isOpened():
                break
        reset_tracker(); c = Counter(line); idx, last, series, confs, t_inf = 0, -1, [], [], 0
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            if idx % stride == 0:
                t = idx / fps; t1 = time.time()
                dets = run(fr, track=True, **p); t_inf += time.time() - t1
                c.update(dets, W, H, t)
                if int(t) != last:
                    last = int(t); series.append(dict(t=last, **count(dets)))
                confs += [d["conf"] for d in dets]
                vw.write(annotate(fr, dets, c))
            idx += 1; job["progress"] = round(idx / max(N, 1), 3)
        cap.release(); vw.release()
        n = max(idx // stride, 1)
        job.update(status="done", progress=1, out=out, result=dict(
            total=c.totals(), cross=c.cross, events=c.events, series=series, duration=round(idx / fps, 1),
            processing_time_ms=round((time.perf_counter() - processing_started) * 1000),
            avg_conf=round(float(np.mean(confs)), 3) if confs else 0, peak=max([sum(s[k] for k in CLASSES) for s in series] or [0]),
            fps=round(n / t_inf, 1) if t_inf else 0))
    except Exception as e:
        job.update(status="error", error=str(e))
    finally:
        try: os.remove(path)
        except OSError: pass


@app.post("/api/video")
def api_video():
    f = request.files.get("video")
    if f is None or not f.filename:
        return jsonify(error="No video was uploaded."), 400
    jid = uuid.uuid4().hex[:10]; path = os.path.join(WORK, jid + "_in" + os.path.splitext(f.filename)[1][:6])
    f.save(path); p, line = params()
    JOBS[jid] = dict(status="running", progress=0)
    threading.Thread(target=process, args=(jid, path, p, line, max(1, int(request.form.get("stride", 1)))), daemon=True).start()
    return jsonify(job=jid)


@app.get("/api/job/<jid>")
def api_job(jid):
    j = JOBS.get(jid)
    if not j:
        return jsonify(error="Unknown job."), 404
    return jsonify({k: v for k, v in j.items() if k != "out"})


@app.get("/api/job/<jid>/video")
def api_job_video(jid):
    j = JOBS.get(jid)
    if not j or j.get("status") != "done":
        return jsonify(error="Not ready."), 404
    return send_file(j["out"], mimetype="video/mp4", download_name="vehiclesense_annotated.mp4")


@app.get("/api/job/<jid>/csv")
def api_job_csv(jid):
    j = JOBS.get(jid)
    if not j or j.get("status") != "done":
        return jsonify(error="Not ready."), 404
    s = io.StringIO(); w = csv.writer(s)
    w.writerow(["time_s", "track_id", "class", "direction"])
    w.writerows([[e["t"], e["id"], e["cls"], e["dir"]] for e in j["result"]["events"]])
    w.writerow([]); w.writerow(["second", *CLASSES])
    w.writerows([[x["t"], *[x[k] for k in CLASSES]] for x in j["result"]["series"]])
    return send_file(io.BytesIO(s.getvalue().encode()), mimetype="text/csv", download_name="vehiclesense_session.csv")


if __name__ == "__main__":
    print(f"Device: {DEVICE} | weights: {YOLO_PATH if FINETUNED else 'yolov8n.pt (COCO fallback)'}")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), threaded=True)
