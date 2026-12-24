# Cross-platform face-processing architecture

## Product goal

Keep one Busywallet AI interface across Android and Windows while using a platform-appropriate local inference engine. The GitHub Pages app remains the shared camera interface. A first Windows-only classical landmark-warp face-swap prototype is now in the repository; Android inference remains separate and unfinished.

## Platform adapters

### Android

- Ship the shared web interface as an installable PWA first.
- Use browser camera APIs over HTTPS.
- Keep camera frames and reference images on-device.
- Add a native Android inference adapter only after selecting a model whose licence permits the intended distribution and use.
- Do not assume the Windows Deep-Live-Cam desktop application or its Python/CUDA runtime can run inside Android Chrome.

### Windows

- Keep the same web interface.
- Run a separately installed local inference service on the user's PC.
- The web UI connects only to a loopback endpoint (127.0.0.1), never a public unauthenticated inference endpoint.
- The Windows adapter can expose health, capabilities, start/stop session, and processed-frame transport.
- OBS Virtual Camera can be an optional output route; it is not required for the in-app preview.

## Shared adapter contract

A platform adapter should expose:

- `getCapabilities()`: platform, model availability, acceleration providers, maximum supported input size.
- `startSession({ consent, reference })`: reject unless the user has confirmed permission to use the reference likeness.
- `processFrame(frame)`: return a processed frame and timing metadata; never upload by default.
- `stopSession()`: release camera, model, and GPU resources.

The UI must display whether it is showing camera preview, face detection, or actual face replacement. Never label detection as swapping.

## Windows local-service security

- Bind only to `127.0.0.1`; do not bind to `0.0.0.0`.
- Require a short-lived session token and validate the browser origin.
- Do not log image bytes, frames, or reference images.
- Do not persist frames or reference images unless the user explicitly requests an export.
- Stop processing immediately when the user ends the session or revokes consent.

## Model and distribution gate

Deep-Live-Cam's application code and its model weights have separate licensing terms. InsightFace states that its code is MIT-licensed, while model weights are generally restricted to non-commercial research unless separately licensed; it specifically asks users to contact it about licensing for Inswapper models. Do not bundle, host, redistribute, or enable commercial use of those weights without written permission or a verified alternative licence.

Before implementing a production inference adapter, record the exact model name, source, version, checksum, licence text, commercial-use permission, redistribution permission, and supported runtimes.

## Release stages

1. Stable responsive camera preview and local face detection (implemented).
2. Windows classic landmark-warp prototype and local frame transport (implemented; device testing pending).
3. Measure Windows quality, latency, and stability on real hardware; harden local service security.
4. Implement an Android-compatible on-device adapter and test on real Android devices.
5. Evaluate a separately licensed neural model if higher-fidelity identity transfer is required.
6. Add optional OBS output and video-call integrations only after local processing is reliable.
7. Package, sign, and test the Windows installer and Android application.

## Current status

- Shared web UI: present.
- Android browser camera preview: present; actual Android face-swap inference is not implemented.
- Windows browser camera preview: present.
- Windows local landmark-warp face-swap prototype: implemented in `windows-companion/`; requires setup and hardware testing.
- Neural/generative face replacement: not implemented.
- OBS / video-call transport: not implemented.
