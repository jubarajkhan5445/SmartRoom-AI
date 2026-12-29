import os, threading, time
import cv2

class CameraManager:
    """The only owner of the webcam. A background thread keeps the newest frame."""
    def __init__(self, index):
        self.index, self.frame, self.stamp = index, None, 0.0
        self.error = "Camera is starting"
        self.lock, self.stop_event = threading.Lock(), threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self.thread.start()

    def _run(self):
        cap = None
        while not self.stop_event.is_set():
            if cap is None or not cap.isOpened():
                cap = cv2.VideoCapture(self.index, cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
            ok, frame = cap.read() if cap.isOpened() else (False, None)
            if ok:
                with self.lock:
                    self.frame, self.stamp, self.error = frame, time.time(), ""
                time.sleep(0.03)
            else:
                self.error = f"Cannot read camera {self.index}. Close other camera apps or change CAMERA_INDEX in .env"
                cap.release()
                cap = None
                self.stop_event.wait(2)
        if cap is not None:
            cap.release()

    def read(self):
        with self.lock:
            if self.frame is None or time.time() - self.stamp > 2:
                return None
            return self.frame.copy()

    def stop(self):
        self.stop_event.set()
        if self.thread.is_alive():
            self.thread.join(timeout=3)
