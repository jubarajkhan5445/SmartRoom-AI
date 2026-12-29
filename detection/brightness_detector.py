import cv2

def brightness(frame):
    percent = round(float(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).mean()) / 255 * 100)
    label = "DARK" if percent < 30 else "BRIGHT" if percent > 70 else "NORMAL"
    return percent, label
