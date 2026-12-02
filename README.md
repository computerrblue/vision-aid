# Vision Aid — Group 5 (Sprint 3: Implementation & Testing)

Mobile app that describes objects in front of the phone camera for visually impaired users.
**Tech stack: Python + Flask** (server, object detection) and a **mobile web app** for Android Chrome
(camera, big buttons, speech output, voice commands). The app can be added to the home screen.

```
 Android phone (Chrome)                         Laptop (Python + Flask)
 ┌──────────────────────────┐   JPEG frame      ┌──────────────────────────────┐
 │ MainWindow (index.html)  │ ───────────────▶  │ server.py  /api/describe     │
 │ CameraManager            │                   │ AppController                │
 │ SpeechOutput (phone TTS) │ ◀───────────────  │ ObjectDetector (YOLOv8n)     │
 │ VoiceCommandListener     │   sentence (JSON) │ DescriptionBuilder           │
 │ PermissionManager        │ ── text ───────▶  │ CommandParser  /api/command  │
 │ AppClient (app.js)       │                   │ MessageProvider /api/messages│
 └──────────────────────────┘                   └──────────────────────────────┘
```

## 1. Setup (laptop)
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```
Model: run `python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"` once, then move
`yolov8n.pt` into the `models/` folder.

## 2. Run
```bash
python server.py
```
It prints an address like `https://192.168.1.23:5000`.

1. Connect the **phone and the laptop to the same Wi-Fi**. If the university Wi-Fi blocks this,
   turn on the phone's **hotspot** and connect the laptop to it.
2. Open the address in **Chrome on the phone**. Chrome warns about the certificate (it is self-signed):
   tap **Advanced → Proceed**. HTTPS is needed because phones only allow the camera on secure pages.
3. Allow the camera (and the microphone for Listen).
4. Optional: Chrome menu ⋮ → **Add to Home screen** — it then opens like a normal app.

If Windows asks about the firewall for Python, allow access on private networks.

## 3. Use
**Describe** (big button) · **Repeat** · **Stop** · **Listen** (then say *describe / repeat / stop / help*) · **Help**.
Works with TalkBack: every button has a spoken label and every message is announced.

## 4. Tests
```bash
python -m pytest -v          # server: detection, description, commands, API, privacy, errors
npm test                     # phone: speech, camera, voice commands, whole app (Node.js 18+)
```
Tests use fake camera / model / speech / microphone, so they run on any computer.

## Structure
| File | Class | Requirements |
|---|---|---|
| web/index.html, web/style.css | MainWindow | FR07, NFR03 |
| web/js/app.js | AppClient (phone part of AppController) | FR02–FR08 |
| web/js/camera_manager.js | CameraManager | FR02, FR08, NFR04 |
| web/js/permission_manager.js | PermissionManager | FR01 |
| web/js/speech_output.js | SpeechOutput | FR04, NFR01 |
| web/js/voice_listener.js | VoiceCommandListener | FR05, NFR04 |
| server.py | Flask API | FR02, FR05 |
| visionaid/controller.py | AppController (server part) | FR02, FR03, FR05, FR06, NFR04, NFR05 |
| visionaid/object_detector.py | ObjectDetector | FR02, NFR02, NFR06 |
| visionaid/description_builder.py | DescriptionBuilder | FR03, FR06 |
| visionaid/command_parser.py | CommandParser | FR05 |
| visionaid/message_provider.py | MessageProvider | FR01, FR06, FR07, NFR05 |
