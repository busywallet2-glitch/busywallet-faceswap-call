# Busywallet Windows companion — scaffold

This is only a local health-check service. It does **not** run Deep-Live-Cam,
load a model, accept camera frames, or perform face replacement.

## Requirements

- Windows 10/11
- Python 3.10 or newer

## Start

1. Install Python from https://www.python.org/downloads/windows/ if needed.
2. Open PowerShell in this folder.
3. Run:

```powershell
py .\server.py
```

4. Keep the PowerShell window open while testing the web app.
5. Open the Busywallet web app in the browser. The engine status should change
   to "Windows service detected; inference not ready".

The service binds only to 127.0.0.1 and allows browser health checks only from
the published GitHub Pages origin. It does not accept or store image/video data.

## Not implemented yet

- Face-swap inference
- Model download or model weights
- Frame processing endpoints
- OBS Virtual Camera
- Calling, streaming, or voice features

Before adding inference, select a model/runtime with documented permission for
the intended commercial use and redistribution. The service must then add
authentication, strict input validation, resource limits, and explicit consent
checks before processing any image or video.
