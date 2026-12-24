# Commercial face-swap engine evaluation

This document separates face-swap identity replacement from ordinary face tracking and AR effects. A commercial licence for a face-tracking SDK does not automatically grant rights to a face-identity replacement model.

## Candidate routes

| Route | What the public material says | Fit for BUSY WALLET AI | Open requirement |
|---|---|---|---|
| InsightFace enterprise | Offers a managed face-swap API and separately reviewed commercial model licensing. Pricing and access are scoped individually. | Strong candidate to evaluate for high-fidelity identity replacement; managed API avoids shipping model weights. | Obtain written commercial approval, API documentation, data-retention terms, permitted use cases, pricing, and real-time video latency/SLA. |
| Magic Hour API | Offers face-swap APIs for photos and videos, developer access, free starter credits, and commercial use under qualifying paid plans/credits. | Candidate for photo/video workflows and a cloud-based first release. | Confirm endpoint limits, output retention, pricing per video duration/resolution, commercial rights for app end users, and whether live streaming is supported. |
| Banuba Face AR SDK | Offers face tracking, AR effects, virtual backgrounds, and touch-up across Android, web, and desktop; licence is project/MAU based. | Useful for face tracking and visual effects, but public product descriptions do not establish that it provides identity face replacement. | Request written confirmation of identity-swap capability before treating it as the face-swap engine. |

## Product architecture recommendation

1. Keep the current browser UI and local camera preview.
2. Keep the Windows landmark-warp engine as a clearly labelled fallback/demo, not the premium neural engine.
3. Add a provider adapter on a backend. Never put a commercial API secret in index.html, JavaScript, or the mobile app.
4. Before sending media to a provider, show a clear upload/processing notice and obtain explicit consent for the likeness and cloud processing.
5. Keep provider credentials server-side; issue short-lived app session tokens to clients; enforce per-user quotas, rate limits, and spending caps.
6. Store only the minimum media required for a job. Set explicit deletion rules and disclose provider retention accurately.
7. Do not advertise real-time face replacement or live-call support until the selected vendor confirms streaming support and measured latency.

## Release gate

Do not enable paid customer access until the team has:
- A signed commercial agreement covering the exact model/API, app distribution, end-user use, and outputs.
- Written confirmation of retention, deletion, training-use, and geographic processing terms.
- A working integration tested with consented sample media on Android and Windows.
- Measured quality, latency, failure rates, and cost per minute or per output.
- Abuse controls for impersonation, non-consensual imagery, minors, and other prohibited uses.

## Public references checked

- InsightFace enterprise face swapping and licensing: https://www.insightface.ai/solutions/face-swapping
- Magic Hour face-swap API and commercial-use information: https://magichour.ai/api/face-swap
- Banuba Face AR SDK pricing and platform coverage: https://www.banuba.com/pricing

These pages describe vendor offerings, not a licence for BUSY WALLET AI. Obtain and review the actual contract and current technical documentation before integration.
