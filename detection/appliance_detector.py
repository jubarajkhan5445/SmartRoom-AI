"""Light/fan state from two boxes marked with mark.py. UNKNOWN when unsure."""
import json, time
from collections import deque
from pathlib import Path
import cv2

FILE = Path(__file__).resolve().parent.parent / "regions.json"
history, last = deque(maxlen=8), {"patch": None, "time": 0.0}

def crop(gray, box):
    x, y, w, h = box
    return gray[y:y + h, x:x + w]

def light_value(gray, box):
    """Bulb area brightness compared with the whole picture."""
    return float(crop(gray, box).mean() / max(gray.mean(), 1))

def appliance_states(frame):
    states = {"fan": "UNKNOWN", "light": "UNKNOWN"}
    try:
        regions = json.loads(FILE.read_text())
    except (OSError, ValueError):
        return states
    if list(frame.shape[:2]) != regions.get("size"):
        return states
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    value = light_value(gray, regions["light"])
    on, off = regions.get("on"), regions.get("off")
    if on is not None and off is not None and abs(on - off) >= 0.08:
        position = (value - off) / (on - off)
        if position > 0.65:
            states["light"] = "ON"
        elif position < 0.35:
            states["light"] = "OFF"

    patch = cv2.GaussianBlur(crop(gray, regions["fan"]), (5, 5), 0)
    now = time.time()
    if now - last["time"] > 3:
        history.clear()
        last["patch"] = None
    if last["patch"] is not None and last["patch"].shape == patch.shape:
        history.append((cv2.absdiff(patch, last["patch"]) > 12).mean() > 0.02)
    last.update(patch=patch, time=now)
    if len(history) == history.maxlen:
        if sum(history) >= 5:
            states["fan"] = "ON"
        elif sum(history) == 0:
            states["fan"] = "OFF"
    return states
