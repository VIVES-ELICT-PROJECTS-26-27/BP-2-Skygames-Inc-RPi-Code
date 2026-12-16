"""Stuurt frames + detecties vanuit je model-script naar de webapp.

pip install websocket-client opencv-python
Omgevingsvariabelen:  WEBAPP=wss://<jouw-webapp>.azurewebsites.net   INGEST_TOKEN=<token>
Wordt alleen actief als WEBAPP_STREAM=1 (de launcher zet dat).

Gebruik in een model-script:
    from webapp_stream import WebappStream, norm_box
    stream = WebappStream()
    ...
    stream.send(frame, [{"label": "persoon", "score": 0.9, "box": norm_box(x1, y1, x2, y2, w, h)}])
"""
import json, os, threading, time
import cv2

try:
    import websocket  # websocket-client
except ImportError:
    websocket = None


def norm_box(x1, y1, x2, y2, w, h):
    """Pixelhoeken -> genormaliseerd [x, y, w, h] (0..1), zoals de webapp verwacht."""
    return [x1 / w, y1 / h, (x2 - x1) / w, (y2 - y1) / h]


class WebappStream:
    def __init__(self, fps=10, width=640, quality=60):
        base = os.environ.get("WEBAPP", "").rstrip("/")
        token = os.environ.get("INGEST_TOKEN", "")
        self.enabled = bool(base) and os.environ.get("WEBAPP_STREAM") == "1" and websocket is not None
        if os.environ.get("WEBAPP_STREAM") == "1" and websocket is None:
            print("[webapp] pip install websocket-client")
        self.url = f"{base}/ingest?token={token}"
        self.interval, self.width, self.quality = 1.0 / fps, width, quality
        self._latest, self._last = None, 0.0
        self._lock, self._new = threading.Lock(), threading.Event()
        if self.enabled:
            threading.Thread(target=self._run, daemon=True).start()

    def send(self, frame, detections=None):
        """Snel en niet-blokkerend: houdt enkel het nieuwste frame bij en begrenst de fps."""
        if not self.enabled:
            return
        now = time.time()
        if now - self._last < self.interval:
            return
        self._last = now
        with self._lock:
            self._latest = (frame.copy(), detections or [])
        self._new.set()

    def _run(self):
        while True:
            try:
                ws = websocket.create_connection(self.url, timeout=10)
                print("[webapp] verbonden")
                while True:
                    if not self._new.wait(5):
                        ws.ping()                      # houd de verbinding open
                        continue
                    self._new.clear()
                    with self._lock:
                        frame, dets = self._latest
                    h, w = frame.shape[:2]
                    if w > self.width:
                        frame = cv2.resize(frame, (self.width, int(h * self.width / w)))
                    ok, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, self.quality])
                    if not ok:
                        continue
                    ws.send(json.dumps({"detecties": dets}))   # eerst detecties, dan het bijhorende frame
                    ws.send_binary(jpg.tobytes())
            except Exception as e:
                print(f"[webapp] verbinding weg ({e}), opnieuw in 2 s")
                time.sleep(2)
