# SmartRoom AI

## Setup (Windows + VS Code)
1. Install Python 3.10-3.12 from python.org and tick **Add Python to PATH**.
2. Extract the ZIP and open the `SmartRoom-AI` folder in VS Code.
3. Open Terminal and run `.\scripts\install.bat`. It installs packages (large download) and asks for a dashboard password.
4. Run `.\scripts\start.bat`.
5. Open http://127.0.0.1:5000

Settings such as camera number and confidence are in `.env`. Change the password with `.venv\Scripts\python config.py`, then restart.

## Public HTTPS with Cloudflare Tunnel
Install: `winget install --id Cloudflare.cloudflared`, then open a new terminal.

**Temporary URL (testing):** keep the app running and, in a second terminal:

    cloudflared tunnel --url http://127.0.0.1:5000

Open the `trycloudflare.com` address it prints.

**Your own domain** (domain must be on Cloudflare):

    cloudflared tunnel login
    cloudflared tunnel create smartroom
    cloudflared tunnel route dns smartroom room.example.com
    cloudflared tunnel run --url http://127.0.0.1:5000 smartroom

The PC, app, webcam and tunnel must all stay on. Use a strong password and tell people in the room that they are on camera.

## Problems
- Camera offline: close Zoom/Teams, allow camera access in Windows settings, or try `CAMERA_INDEX=1`.
- Person count UNKNOWN: read the message on the dashboard; the first run needs internet to get the model.
- Fan and light always show UNKNOWN: no trained model is included. Add one in `detection/appliance_detector.py`.
