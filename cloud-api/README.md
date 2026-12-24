# Busywallet AI cloud API

This is a deployment scaffold for the Android-first cloud-processing path. It is **not yet a face-swap engine**. It currently exposes:

- `GET /health` — service health.
- `GET /api/capabilities` — reports that photo, video, and live-stream processing are disabled.
- `POST /api/face-swap` — deliberately returns HTTP 503 until the security and provider work is complete.

## Deploy on Render

The repository-root `render.yaml` defines the service. In Render, create a Blueprint from this GitHub repository and review the service settings before deploying.

Set `APP_ORIGIN` to the exact hosted app origin. Keep `FACE_SWAP_PROVIDER=disabled` until a provider adapter is implemented and tested.

## Required before enabling processing

1. Choose a provider and confirm commercial-use rights for the intended app and distribution model.
2. Add real user authentication. A public static website cannot safely keep a shared application secret in browser JavaScript.
3. Store the provider API key only as a Render secret/environment variable. Never put it in GitHub, HTML, JavaScript, or a mobile app.
4. Add explicit consent, request-size limits, rate limits, per-user quotas, spend caps, idempotency, and abuse monitoring.
5. Define upload/output retention and deletion behavior; avoid logging media or provider credentials.
6. Implement provider upload, job creation, status polling/webhooks, and result delivery.
7. Test on Android and verify provider latency, privacy, cost, and failure handling.

A photo/video generation API is asynchronous batch processing. It is not a real-time video-call face-swap stream. Live calls need a separate low-latency streaming engine and must be tested independently.
