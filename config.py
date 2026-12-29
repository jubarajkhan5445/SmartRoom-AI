"""Settings from .env. Run `python config.py` to set the dashboard password."""
import os, secrets
from getpass import getpass
from pathlib import Path
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "")
PASSWORD_HASH = os.getenv("PASSWORD_HASH", "")
CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "0"))
CONFIDENCE = float(os.getenv("CONFIDENCE", "0.45"))
INTERVAL = float(os.getenv("PROCESS_INTERVAL", "0.5"))
MODEL_PATH = str(BASE / os.getenv("MODEL_PATH", "models/yolov8n.pt"))
PORT = int(os.getenv("PORT", "5000"))
SECURE_COOKIE = os.getenv("SECURE_COOKIE", "0") == "1"

def setup():
    password = getpass("New dashboard password (min 8 characters, typing is hidden): ")
    if len(password) < 8 or password != getpass("Type it again: "):
        raise SystemExit("Too short or not matching. Run: python config.py")
    env = BASE / ".env"
    source = env if env.exists() else BASE / ".env.example"
    lines = [l for l in source.read_text().splitlines()
             if not l.startswith(("SECRET_KEY=", "PASSWORD_HASH="))]
    lines += [f"SECRET_KEY='{secrets.token_hex(32)}'",
              f"PASSWORD_HASH='{generate_password_hash(password)}'"]
    env.write_text("\n".join(lines) + "\n")
    print("Saved to .env")

if __name__ == "__main__":
    setup()
