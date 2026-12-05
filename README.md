# Busywallet AI Face Swap

A cross-platform, consent-first camera and face-effects application in development.

## Target platforms

- **Web:** Chrome and Edge on desktop and Android, using secure camera access.
- **Windows:** desktop packaging with GPU acceleration where supported.
- **Android:** installable mobile application, subject to device compatibility and performance testing.

The intended architecture is one shared application experience with platform-specific inference adapters. The current repository is the web preview; native Windows and Android packages have not yet been built.

## Current working preview

Open: https://busywallet2-glitch.github.io/busywallet-faceswap-call/

The current preview includes:
- Responsive camera workspace with explicit start and stop controls.
- Front/rear camera switching where the device exposes both cameras.
- Browser capability and camera diagnostics.
- Browser-local face detection with an on-screen tracking box and facial keypoints.
- Local reference-image preview (the image is not uploaded and is not used for replacement).
- Installable web-app metadata and a service worker.

Camera access requires HTTPS or localhost. Camera frames remain in the browser in this starter build.

## What is not implemented yet

The current preview is **not yet a functioning face-swap video-calling app**. These features remain unfinished:
- Actual face replacement, identity transfer, and compositing.
- Live video-call transport and remote participants.
- Voice cloning or voice conversion.
- Windows desktop installer and Android APK.
- Production backend, accounts, payments, and release infrastructure.

A face detector only locates facial features; it does not replace a face. The interface must not claim that a live swap is active until the inference pipeline is integrated and tested.

## Model and consent requirements

Before adding a model, its weights and code must permit the intended distribution and commercial use. Research-only or non-commercial model weights must not be bundled into a paid release. Face and voice processing must be limited to the user's own likeness/voice or material they have explicit permission to use. The app should make camera and processing state visible and must not perform covert recording.

## Development sequence

1. Keep the web camera preview stable across phone and desktop browsers.
2. Select a commercially compatible face-replacement model and verify its model-weight licence.
3. Implement a shared inference interface with separate browser, Windows, and Android backends as needed.
4. Add real-time compositing and performance controls; measure latency, frame rate, memory, battery, and device temperature.
5. Add video-call transport only after local face processing is reliable.
6. Package Windows and Android builds and test on physical devices.
7. Add voice features only with explicit authorization and a suitable licensed engine.

## Local development

Serve the repository root with a static HTTP server and open the page over HTTPS or localhost. No build toolchain is required for the current web preview.

## Release status

**Web camera preview:** implemented and deployed.  
**Browser face detection:** implemented; device testing is still required.  
**Actual face swap:** not implemented.  
**Video calling / voice cloning:** not implemented.  
**Windows / Android native packages:** not implemented.
