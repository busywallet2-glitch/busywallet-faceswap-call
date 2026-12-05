# Busywallet AI Face Swap

A consent-first Android-friendly real-time video-call face-swap project.

## Current repository status
This repository was newly created on 2026-12-05 and initially contained only this README. There was no existing application source, trained face-swap model, backend, Android wrapper, or build workflow to continue from.

## Product requirements
- Mobile-first video-call interface with an explicit Start Camera action.
- Camera permission handling and clear camera-on/camera-off state.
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

## Status
The repository is a starter scaffold, not a completed face-swap application.