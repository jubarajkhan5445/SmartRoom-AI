"""Teach the light: stop the app, then run .venv\\Scripts\\python light.py"""
import json, os
import cv2
import config
from detection.appliance_detector import FILE, light_value

if not FILE.exists():
    raise SystemExit("Run mark.py first.")
regions = json.loads(FILE.read_text())
cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
for key in ("on", "off"):
    input(f"Turn the light {key.upper()}, then press Enter here...")
    for _ in range(60):  # let the camera adjust
        ok, frame = cap.read()
    if not ok or list(frame.shape[:2]) != regions["size"]:
        raise SystemExit("Camera not readable. Stop the app and try again.")
    regions[key] = light_value(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), regions["light"])
cap.release()
print(f"on={regions['on']:.2f} off={regions['off']:.2f}")
if abs(regions["on"] - regions["off"]) < 0.08:
    raise SystemExit("Almost no difference. Run mark.py, box only the bulb, then run light.py again.")
FILE.write_text(json.dumps(regions))
print("Saved. Now run scripts\\start.bat")
