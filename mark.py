"""Stop the app first. Run: .venv\\Scripts\\python mark.py"""
import json, os
import cv2
import config

cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
for _ in range(30):  # let exposure settle
    ok, frame = cap.read()
cap.release()
if not ok:
    raise SystemExit("Camera not readable. Stop the app and try again.")

regions = {"size": list(frame.shape[:2])}
for key, title in [("light", "Drag a tight box on the BULB, press Enter"),
                   ("fan", "Drag a box over the FAN blades, press Enter")]:
    box = cv2.selectROI(title, frame, showCrosshair=False)
    cv2.destroyAllWindows()
    if box[2] == 0 or box[3] == 0:
        raise SystemExit("Nothing selected. Run mark.py again.")
    regions[key] = [int(v) for v in box]

with open(config.BASE / "regions.json", "w") as f:
    json.dump(regions, f)
print("Saved. Now run scripts\\start.bat")
