"""Busywallet AI local face-swap companion.

Prototype classic landmark-warp engine. Frames and reference images stay in RAM
on this PC; the service binds to loopback and never writes media to disk.
Only use images of people who have explicitly authorized this use.
"""
from __future__ import annotations

import base64
import json
import os
import secrets
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from scipy.spatial import Delaunay

HOST = "127.0.0.1"
PORT = 8765
ALLOWED_ORIGIN = "https://busywallet2-glitch.github.io"
MAX_BODY = 12 * 1024 * 1024
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/face_landmarker.task"
)
MODEL_PATH = Path(__file__).with_name("face_landmarker.task")
LICENSE_URL = "https://www.apache.org/licenses/LICENSE-2.0"
_lock = threading.RLock()
# Serialize shared MediaPipe inference and session transitions across HTTP threads.
_inference_lock = threading.Lock()
_session = {"token": None, "reference": None, "expires": 0}
_landmarker = None


def get_landmarker():
    global _landmarker
    if _landmarker is not None:
        return _landmarker
    if not MODEL_PATH.exists():
        tmp = MODEL_PATH.with_suffix(".download")
        urllib.request.urlretrieve(MODEL_URL, tmp)
        tmp.replace(MODEL_PATH)
    options = mp.tasks.vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        num_faces=1,
        min_face_detection_confidence=0.55,
        min_face_presence_confidence=0.55,
        min_tracking_confidence=0.55,
    )
    _landmarker = mp.tasks.vision.FaceLandmarker.create_from_options(options)
    return _landmarker


def decode_image(value: str):
    if not isinstance(value, str):
        raise ValueError("Image data is missing.")
    if value.startswith("data:"):
        value = value.split(",", 1)[-1]
    raw = base64.b64decode(value, validate=True)
    if len(raw) > MAX_BODY:
        raise ValueError("Image is too large.")
    arr = np.frombuffer(raw, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Image could not be decoded.")
    h, w = image.shape[:2]
    if w > 1280 or h > 1280:
        scale = 1280 / max(w, h)
        image = cv2.resize(image, (int(w * scale), int(h * scale)))
    return image


def landmarks(image):
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = get_landmarker().detect(mp_image)
    if not result.face_landmarks:
        return None
    h, w = image.shape[:2]
    return np.array(
        [(p.x * w, p.y * h) for p in result.face_landmarks[0]],
        dtype=np.float32,
    )


def warp_triangle(src, dst, src_tri, dst_tri):
    r1 = cv2.boundingRect(np.float32([src_tri]))
    r2 = cv2.boundingRect(np.float32([dst_tri]))
    if r1[2] < 2 or r1[3] < 2 or r2[2] < 2 or r2[3] < 2:
        return
    src_crop = src[r1[1]:r1[1]+r1[3], r1[0]:r1[0]+r1[2]]
    src_local = np.float32([[p[0]-r1[0], p[1]-r1[1]] for p in src_tri])
    dst_local = np.float32([[p[0]-r2[0], p[1]-r2[1]] for p in dst_tri])
    matrix = cv2.getAffineTransform(src_local, dst_local)
    warped = cv2.warpAffine(
        src_crop, matrix, (r2[2], r2[3]),
        flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101
    )
    mask = np.zeros((r2[3], r2[2], 3), dtype=np.float32)
    cv2.fillConvexPoly(mask, np.int32(dst_local), (1.0, 1.0, 1.0), 16)
    roi = dst[r2[1]:r2[1]+r2[3], r2[0]:r2[0]+r2[2]]
    if roi.shape[:2] != warped.shape[:2]:
        return
    roi[:] = (roi.astype(np.float32) * (1-mask) + warped.astype(np.float32) * mask).clip(0,255).astype(np.uint8)


def swap_face(reference, target):
    ref_points = landmarks(reference)
    dst_points = landmarks(target)
    if ref_points is None:
        raise ValueError("No clear face found in the reference image.")
    if dst_points is None:
        raise ValueError("No face found in the live camera frame.")

    count = min(len(ref_points), len(dst_points), 468)
    ref_points = ref_points[:count]
    dst_points = dst_points[:count]
    h, w = target.shape[:2]
    ref_hull_indices = cv2.convexHull(ref_points, returnPoints=False).flatten()
    dst_hull = dst_points[ref_hull_indices]
    triangulation = Delaunay(dst_points, qhull_options="QJ")
    warped = target.copy()

    for simplex in triangulation.simplices:
        ids = simplex
        warp_triangle(
            reference, warped,
            ref_points[ids].astype(np.float32),
            dst_points[ids].astype(np.float32),
        )

    hull = cv2.convexHull(dst_hull.astype(np.int32))
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillConvexPoly(mask, hull, 255)
    # Slightly contract the boundary to reduce hair/background contamination.
    kernel = np.ones((7, 7), np.uint8)
    mask = cv2.erode(mask, kernel, iterations=1)
    x, y, ww, hh = cv2.boundingRect(hull)
    center = (x + ww // 2, y + hh // 2)
    try:
        return cv2.seamlessClone(warped, target, mask, center, cv2.NORMAL_CLONE)
    except cv2.error:
        alpha = cv2.GaussianBlur(mask, (0, 0), 7).astype(np.float32)[:, :, None] / 255.0
        return (warped * alpha + target * (1-alpha)).clip(0,255).astype(np.uint8)


def json_bytes(payload):
    return json.dumps(payload).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _fmt, *_args):
        return

    def end_headers(self):
        origin = self.headers.get("Origin")
        if origin == ALLOWED_ORIGIN:
            self.send_header("Access-Control-Allow-Origin", ALLOWED_ORIGIN)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Busywallet-Token")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def respond(self, status, payload):
        body = json_bytes(payload)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        return self.headers.get("Origin") == ALLOWED_ORIGIN

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length < 2 or length > MAX_BODY:
            raise ValueError("Request size is invalid.")
        return json.loads(self.rfile.read(length))

    def do_OPTIONS(self):
        if not self.allowed():
            self.send_error(403)
            return
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        if self.path != "/health" or not self.allowed():
            self.send_error(403)
            return
        ready = MODEL_PATH.exists()
        self.respond(200, {
            "service": "busywallet-local-engine",
            "version": "0.2.0-classic-warp",
            "ready": True,
            "inferenceReady": ready,
            "landmarkModelLicense": "Apache-2.0",
            "engine": "MediaPipe landmarks + OpenCV triangle warp",
            "neuralSwapModelAvailable": False,
            "notice": "Apache-2.0 applies to the MediaPipe landmark model; this prototype uses classical image warping and includes no licensed neural identity-swap weights.",
            "licenseUrl": LICENSE_URL,
        })

    def do_POST(self):
        if not self.allowed():
            self.send_error(403)
            return
        try:
            payload = self.read_json()
            if self.path == "/session":
                if payload.get("consent") is not True:
                    self.respond(403, {"error": "Explicit consent is required."})
                    return
                reference = decode_image(payload.get("reference"))
                # Serialize model access and session replacement with frame processing.
                with _inference_lock:
                    if landmarks(reference) is None:
                        self.respond(422, {"error": "No face found in the reference image."})
                        return
                    token = secrets.token_urlsafe(32)
                    with _lock:
                        _session.update(token=token, reference=reference, expires=time.time()+1800)
                self.respond(200, {"ok": True, "token": token, "engine": "classic-landmark-warp"})
                return

            supplied = self.headers.get("X-Busywallet-Token", "")
            if self.path == "/frame":
                frame = decode_image(payload.get("frame"))
                # Keep token validation and inference together so Stop cannot return
                # while an accepted frame is still being processed.
                with _inference_lock:
                    with _lock:
                        expired = bool(_session["token"]) and time.time() >= _session["expires"]
                        if expired:
                            _session.update(token=None, reference=None, expires=0)
                        valid = bool(_session["token"]) and secrets.compare_digest(supplied, _session["token"]) and time.time() < _session["expires"]
                        reference = _session["reference"] if valid else None
                    if not valid:
                        self.respond(401, {"error": "Session expired. Start the session again."})
                        return
                    output = swap_face(reference, frame)
                    ok, encoded = cv2.imencode(".jpg", output, [cv2.IMWRITE_JPEG_QUALITY, 82])
                    if not ok:
                        raise ValueError("Could not encode processed frame.")
                self.respond(200, {"frame": base64.b64encode(encoded).decode("ascii")})
                return

            if self.path == "/session/stop":
                with _inference_lock:
                    with _lock:
                        valid = bool(_session["token"]) and secrets.compare_digest(supplied, _session["token"]) and time.time() < _session["expires"]
                        if valid:
                            _session.update(token=None, reference=None, expires=0)
                if not valid:
                    self.respond(401, {"error": "Session expired. Start the session again."})
                    return
                self.respond(200, {"ok": True})
                return
            self.respond(404, {"error": "Unknown endpoint."})
        except ValueError as exc:
            self.respond(400, {"error": str(exc)})
        except Exception as exc:
            self.respond(500, {"error": "Engine error: " + str(exc)[:240]})


if __name__ == "__main__":
    print(f"Busywallet local face engine on http://{HOST}:{PORT}")
    print("First launch downloads the Apache-2.0 MediaPipe Face Landmarker model.")
    print("Frames are processed in memory; service binds to loopback only.")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
