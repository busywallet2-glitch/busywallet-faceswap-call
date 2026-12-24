# Busywallet AI Face Swap

A consent-first camera and face-effects project with a shared web interface and platform-specific processing engines.

## Open the app

https://busywallet2-glitch.github.io/busywallet-faceswap-call/

## Current capabilities

- Responsive camera preview and front/rear camera switching.
- Browser-local face detection and landmark overlay.
- Local reference-image selection.
- Windows local companion connection.
- **Windows face-swap prototype:** classic facial-landmark triangle warping and OpenCV blending, processed locally on the PC.

The Windows engine is a functional prototype, not a neural identity-generation model. Visual quality varies with face angle, lighting, occlusion, and source-image quality. Performance depends on the PC. It has not yet been tested on the user's Windows hardware.

## Run the Windows face engine

See [Windows companion instructions](windows-companion/README.md).

The companion binds to 127.0.0.1:8765. It downloads the MediaPipe Face Landmarker task model on first use, then accepts consented reference images and camera frames for local processing. Frames and reference images are held in memory, not written to disk.

## Platform status

| Component | Status |
|---|---|
| Web camera preview | Implemented |
| Browser face detection | Implemented |
| Windows landmark-warp face-swap prototype | Implemented in repository; requires Windows setup and device testing |
| Android on-device face-swap engine | Not implemented yet |
| Neural/generative face replacement | Not implemented |
| OBS virtual camera and live calls | Not implemented |
| Native Windows installer / Android APK | Not implemented |

## Commercial engine evaluation

See [commercial engine options and licensing gates](docs/COMMERCIAL_ENGINE_OPTIONS.md) before selecting a neural face-swap provider or enabling paid access.

## Licensing and consent

The current prototype uses the MediaPipe Face Landmarker model, whose model card identifies Apache License 2.0. Preserve the required licence and notices when redistributing the model/runtime. See the [MediaPipe model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20MediaPipe%20Face%20Mesh%20V2.pdf).

Do not bundle Deep-Live-Cam/InsightFace model weights such as Inswapper without verifying separate model-weight rights. Only process a person's likeness when you have their explicit permission. The local companion is an early prototype and needs further security, performance, and compatibility testing before public release.

## Android-first cloud API scaffold

A Render Blueprint and minimal FastAPI service now exist in [cloud-api](cloud-api/README.md). The service is deliberately disabled for media processing: it exposes health/capability checks but returns HTTP 503 for face-swap requests until provider integration, user authentication, consent enforcement, privacy controls, and cost limits are implemented. See [render.yaml](render.yaml) to deploy the scaffold.
