"""Stop the app first.  Add: python enroll.py Jubaraj   Remove: python enroll.py --delete Jubaraj"""
import json, os, sys, time
import cv2
import config
from detection.face_recognizer import DB, FaceRecognizer, load

args = sys.argv[1:]
if args[:1] == ["--delete"] and len(args) == 2:
    data = load()
    print("Deleted" if data.pop(args[1], None) else "Name not found")
    DB.write_text(json.dumps(data), encoding="utf-8")
    raise SystemExit
if len(args) != 1 or args[0].startswith("-") or not args[0].isascii():
    raise SystemExit("Use: python enroll.py Name   (English letters, no spaces)")

rec = FaceRecognizer()
cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
samples, last = [], 0.0
while len(samples) < 20:
    ok, frame = cap.read()
    if not ok:
        raise SystemExit("Camera not readable. Stop the app and try again.")
    faces = rec.faces(frame)
    if len(faces) == 1 and time.time() - last > 0.5:
        samples.append(rec.embed(frame, faces[0]).tolist())
        last = time.time()
    cv2.putText(frame, f"{args[0]}: {len(samples)}/20  one face only, Q = quit", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 220, 0), 2)
    cv2.imshow("Enroll", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        raise SystemExit("Cancelled, nothing saved.")
cap.release()
cv2.destroyAllWindows()
data = load()
data[args[0]] = samples
DB.write_text(json.dumps(data), encoding="utf-8")
print("Saved", args[0])
