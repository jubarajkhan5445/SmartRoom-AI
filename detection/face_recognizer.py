"""Names faces saved with enroll.py. Faces that do not match are 'Unknown'."""
import json, urllib.request
from pathlib import Path
import cv2
import numpy as np

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "faces.json"
ZOO = "https://github.com/opencv/opencv_zoo/raw/main/models/"
YUNET = "face_detection_yunet/face_detection_yunet_2023mar.onnx"
SFACE = "face_recognition_sface/face_recognition_sface_2021dec.onnx"
THRESHOLD = 0.40  # higher = stricter

def model(path):
    file = BASE / "models" / Path(path).name
    if not file.exists():
        print("Downloading", file.name)
        temp = file.with_suffix(".part")
        urllib.request.urlretrieve(ZOO + path, temp)
        temp.replace(file)
    return str(file)

def load():
    try:
        return json.loads(DB.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

class FaceRecognizer:
    def __init__(self):
        self.detector = cv2.FaceDetectorYN.create(model(YUNET), "", (320, 320), 0.85)
        self.sface = cv2.FaceRecognizerSF.create(model(SFACE), "")
        self.known = {n: np.array(v, np.float32) for n, v in load().items()}

    def faces(self, frame):
        self.detector.setInputSize((frame.shape[1], frame.shape[0]))
        found = self.detector.detect(frame)[1]
        return [] if found is None else found

    def embed(self, frame, face):
        vector = self.sface.feature(self.sface.alignCrop(frame, face))[0]
        return vector / np.linalg.norm(vector)

    def name(self, vector):
        scores = {n: float((v @ vector).max()) for n, v in self.known.items()}
        best = max(scores, key=scores.get, default=None)
        return best if best and scores[best] >= THRESHOLD else "Unknown"

    def recognize(self, frame):
        """Returns [(x, y, w, h, name)]."""
        return [(*map(int, f[:4]), self.name(self.embed(frame, f))) for f in self.faces(frame)]
