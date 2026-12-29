import atexit, secrets, threading, time
from datetime import timedelta
from functools import wraps
import cv2
from flask import Flask, Response, abort, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash
import config
from camera.camera_manager import CameraManager
from detection.appliance_detector import appliance_states
from detection.brightness_detector import brightness
from detection.motion_detector import MotionDetector
from detection.person_detector import PersonDetector

app = Flask(__name__)
app.config.update(SECRET_KEY=config.SECRET_KEY or secrets.token_hex(32),
                  SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=config.SECURE_COOKIE,
                  PERMANENT_SESSION_LIFETIME=timedelta(hours=8))

camera = CameraManager(config.CAMERA_INDEX)
state_lock = threading.Lock()
boxes = []
faces = []
failures = []

def empty_status(error=""):
    return {"camera": False, "persons": None, "room": "UNKNOWN", "confidence": None, "motion": None,
            "brightness": None, "level": "UNKNOWN", "fan": "UNKNOWN", "light": "UNKNOWN",
            "error": error, "updated": time.strftime("%H:%M:%S")}

status = empty_status("Starting")

def analyze(frame, person, motion):
    found = person.detect(frame)
    percent, level = brightness(frame)
    data = empty_status(person.error)
    data.update(camera=True, brightness=percent, level=level, motion=motion.detect(frame),
                **appliance_states(frame))
    if found is not None:
        data.update(persons=len(found), room="OCCUPIED" if found else "EMPTY",
                    confidence=round(max(b[4] for b in found) * 100) if found else None)
    return data, found or []

def load_faces():
    try:
        from detection.face_recognizer import FaceRecognizer
        return FaceRecognizer()
    except Exception as exc:
        print("Face recognition unavailable:", exc)

def monitor():
    global status, boxes, faces
    recognizer = load_faces()
    person = PersonDetector(config.MODEL_PATH, config.CONFIDENCE)
    motion = MotionDetector()
    while not camera.stop_event.is_set():
        try:
            frame = camera.read()
            if frame is None:
                motion.previous = None
                data, found = empty_status(camera.error or "Camera stopped sending frames"), []
            else:
                data, found = analyze(frame, person, motion)
        except Exception as exc:
            data, found = empty_status(f"Analysis error: {exc}"), []
        named = []
        if recognizer and data["camera"]:
            try:
                named = recognizer.recognize(frame)
            except Exception as exc:
                print("Face recognition failed:", exc)
        with state_lock:
            status, boxes, faces = data, found, named
        camera.stop_event.wait(config.INTERVAL)

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user"):
            if request.path.startswith("/api"):
                return jsonify(error="login required"), 401
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

def csrf_token():
    return session.setdefault("csrf", secrets.token_hex(16))

app.jinja_env.globals["csrf_token"] = csrf_token

@app.before_request
def check_csrf():
    if request.method == "POST":
        sent = request.form.get("csrf", "")
        if not sent or not secrets.compare_digest(sent.encode(), session.get("csrf", "").encode()):
            abort(400, "Page expired. Go back and refresh.")

@app.after_request
def headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

@app.route("/login", methods=["GET", "POST"])
def login():
    error = "" if config.PASSWORD_HASH else "No password set. Run: python config.py, then restart."
    if request.method == "POST" and config.PASSWORD_HASH:
        now = time.time()
        failures[:] = [t for t in failures if now - t < 300]
        if len(failures) >= 5:
            error = "Too many attempts. Wait 5 minutes."
        elif check_password_hash(config.PASSWORD_HASH, request.form.get("password", "")):
            failures.clear()
            session.clear()
            session.permanent = True
            session["user"] = True
            return redirect(url_for("dashboard"))
        else:
            failures.append(now)
            error = "Wrong password."
    return render_template("login.html", error=error)

@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.get("/")
@login_required
def dashboard():
    return render_template("dashboard.html")

@app.get("/api/status")
@login_required
def api_status():
    with state_lock:
        return jsonify(status)

def stream():
    while not camera.stop_event.is_set():
        frame = camera.read()
        if frame is None:
            return  # the page reconnects when the camera is back
        with state_lock:
            current = list(boxes)
            named = list(faces)
        for x, y, w, h, name in named:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, name, (x, max(y - 8, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        for x1, y1, x2, y2, conf in current:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 220, 0), 2)
            cv2.putText(frame, f"person {conf:.0%}", (x1, max(y1 - 6, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 220, 0), 2)
        ok, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
        if ok:
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg.tobytes() + b"\r\n"
        time.sleep(0.07)

@app.get("/video")
@login_required
def video():
    return Response(stream(), mimetype="multipart/x-mixed-replace; boundary=frame")

if __name__ == "__main__":
    camera.start()
    atexit.register(camera.stop)
    threading.Thread(target=monitor, daemon=True).start()
    print(f"Open http://127.0.0.1:{config.PORT}  (Ctrl+C to stop)")
    app.run(host="127.0.0.1", port=config.PORT, threaded=True, debug=False)
