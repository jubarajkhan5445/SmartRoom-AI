import cv2

class MotionDetector:
    def __init__(self, min_ratio=0.01):
        self.previous, self.min_ratio = None, min_ratio

    def detect(self, frame):
        gray = cv2.cvtColor(cv2.resize(frame, (320, 240)), cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)
        previous, self.previous = self.previous, gray
        if previous is None:
            return None
        mask = cv2.threshold(cv2.absdiff(previous, gray), 25, 255, cv2.THRESH_BINARY)[1]
        return bool(cv2.countNonZero(mask) / mask.size > self.min_ratio)
