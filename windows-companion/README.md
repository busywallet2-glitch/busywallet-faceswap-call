# Busywallet Windows face engine (prototype)

This is a first functional **classical landmark-warp** face replacement engine.
It aligns a reference face to a live frame using facial landmarks, warps the
reference triangles onto the live face, and blends the result. It is not a
generative identity model; quality can vary with pose, lighting, occlusion,
and camera angle.

## Install and run (Windows 10/11)

1. Install Python 3.11 (64-bit): https://www.python.org/downloads/windows/
2. Open PowerShell in this folder.
3. Run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python server.py
```

On first use, the engine downloads Google's MediaPipe Face Landmarker model
to this folder as `face_landmarker.task`. The model card lists Apache 2.0:
https://storage.googleapis.com/mediapipe-assets/Model%20Card%20MediaPipe%20Face%20Mesh%20V2.pdf
The MediaPipe code is also Apache 2.0. Keep the license and notices with
redistributed copies.

The server listens only on 127.0.0.1:8765 and allows the published GitHub Pages
origin. It processes frames in memory and does not write camera/reference
images to disk. Session tokens expire after 30 minutes. Stop the server with
Ctrl+C.

## Endpoints

- GET /health — health and engine status.
- POST /session — JSON { "consent": true, "reference": "<base64 image>" }.
- POST /frame — JSON { "frame": "<base64 JPEG>" }, header
  `X-Busywallet-Token: <session token>`.
- POST /session/stop — stop the active session, same token header.

## Important limitations

- This is a prototype, not production-hardened.
- One active session per local service.
- Classic landmark warping is not equivalent to neural face reenactment.
- No voice cloning, recording, calling, or OBS virtual camera.
- The Android browser currently has no on-device swap backend.
- Only process images of people who explicitly consent to this use.
