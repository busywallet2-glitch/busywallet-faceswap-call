"""Busywallet AI cloud API scaffold.

This service intentionally does not accept or forward media yet. A provider adapter,
user authentication, upload-retention policy, consent audit, and cost controls must
be implemented before enabling paid face-swap requests.
"""
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

APP_ORIGIN = os.getenv(
    "APP_ORIGIN",
    "https://busywallet2-glitch.github.io",
).rstrip("/")
PROVIDER = os.getenv("FACE_SWAP_PROVIDER", "disabled").strip().lower()

app = FastAPI(
    title="Busywallet AI API",
    version="0.1.0-scaffold",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[APP_ORIGIN],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    return response

@app.get("/health")
async def health():
    return {
        "service": "busywallet-ai-cloud-api",
        "status": "ok",
        "version": app.version,
    }

@app.get("/api/capabilities")
async def capabilities():
    configured = PROVIDER not in ("", "disabled", "none")
    return {
        "provider": PROVIDER if configured else None,
        "providerConfigured": configured,
        "photoSwap": False,
        "videoSwap": False,
        "liveStreamingSwap": False,
        "message": (
            "Provider name is configured, but no provider adapter is enabled."
            if configured
            else "Cloud face-swap processing is not connected yet."
        ),
    }

@app.post("/api/face-swap")
async def face_swap_not_enabled():
    raise HTTPException(
        status_code=503,
        detail=(
            "Face-swap processing is not enabled. Configure a licensed provider, "
            "user authentication, consent checks, upload controls, and cost limits first."
        ),
    )

@app.exception_handler(Exception)
async def unexpected_error_handler(_request, _exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Unexpected server error."},
    )
