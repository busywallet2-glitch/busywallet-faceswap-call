# Busywallet AI Face Swap

A consent-first Android-friendly real-time video-call face-swap project.

## Current repository status
This repository was newly created on 2026-12-05 and initially contained only this README. There was no existing application source, trained face-swap model, backend, Android wrapper, or build workflow to continue from.

## Product requirements
- Mobile-first video-call interface with an explicit Start Camera action.
- Camera permission handling and clear camera-on/camera-off state.
- Front/rear camera switching on devices that expose both cameras.
- Local browser capability diagnostics for HTTPS, WebGPU, and WebRTC.
- Real-time face replacement only after a properly licensed model and inference pipeline are integrated.
- Optional voice features only for voices the user owns or has explicit permission to use.
- No covert recording, impersonation, or non-consensual synthetic media.
- Android packaging after the web app and inference pipeline are validated.

## Important implementation boundary
A camera preview or face detector is not a face-swap engine. This project must not label itself as performing a live swap until a compatible, licensed model is actually loaded and tested on supported devices. Model licensing, mobile performance, and real-device validation are release gates.

## Run locally
Serve the repository root with any static HTTP server, then open the site on Android Chrome. Camera access requires HTTPS or localhost.

## Roadmap
1. Build and test the responsive camera-call shell.
2. Integrate a model whose licence permits the intended commercial/non-commercial use.
3. Implement frame-by-frame inference, compositing, and thermal/performance controls.
4. Add explicit consent and voice controls.
5. Validate on the target Android phone.
6. Produce a signed Android package and publish release artifacts.

## Current implementation
- Mobile-first camera preview with explicit start/stop controls.
- Front/rear camera switching and local browser capability diagnostics.
- Live camera diagnostics showing browser-reported resolution, frame rate, and selected camera direction.
- Approximate face-detection update rate displayed during an active session; this is a runtime diagnostic, not a face-swap performance claim.
- Browser-local face detection using MediaPipe Face Detection; a tracking box and facial keypoints are drawn over the preview.
- Camera frames are processed in the browser and are not sent to this repository or an application server by this starter build.
- Face reference image selection is only a local preview; it is not used to replace a face.

## Remaining work
- Integrate and validate a properly licensed face-replacement model suitable for the target Android device.
- Implement real-time compositing and measure frame rate, latency, battery use, and device temperature.
- Add a genuine video-call transport layer before describing the app as a video-calling product.
- Add authorized voice features only after the face pipeline is stable.
- Test on physical Android devices and package a signed Android app.

## Status
The camera and local face-detection preview are implemented. Real-time face replacement, voice cloning, video calling, and an Android APK are not implemented yet.