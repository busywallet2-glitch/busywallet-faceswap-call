"""Entry point for the Busywallet local face-swap engine."""
from http.server import ThreadingHTTPServer
from face_swap import Handler, HOST, PORT

if __name__ == "__main__":
    print(f"Busywallet local face engine on http://{HOST}:{PORT}")
    print("First launch downloads the Apache-2.0 MediaPipe Face Landmarker model.")
    print("Frames are processed in memory; service binds to loopback only.")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
