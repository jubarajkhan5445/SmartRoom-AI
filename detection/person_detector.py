class PersonDetector:
    def __init__(self, model_path, confidence):
        self.confidence, self.model, self.error = confidence, None, ""
        try:
            from ultralytics import YOLO
            self.model = YOLO(model_path)  # downloads yolov8n.pt on first run
        except Exception as exc:
            self.error = f"Person detection unavailable: {exc}"

    def detect(self, frame):
        """Returns [(x1, y1, x2, y2, confidence)], or None if it cannot tell."""
        if self.model is None:
            return None
        try:
            result = self.model.predict(frame, classes=[0], conf=self.confidence, imgsz=480, verbose=False)[0]
            self.error = ""
            return [(*map(int, b.xyxy[0].tolist()), float(b.conf[0])) for b in result.boxes]
        except Exception as exc:
            self.error = f"Detection failed: {exc}"
            return None
