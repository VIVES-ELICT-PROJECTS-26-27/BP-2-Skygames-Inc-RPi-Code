"""Gedeelde helper: device en videobron die main.py doorgeeft via env-variabelen."""
import os
from pathlib import Path
import cv2

HERE = Path(__file__).parent              # map met de modelbestanden (.pt / .xml)
DEVICE = os.getenv("DETECT_DEVICE", "cpu")
HALF = DEVICE != "cpu"                    # FP16 op de GPU = sneller
IMG_EXT = (".jpg", ".jpeg", ".png")
RAW_FRAME = "images&videos/capture_raw.png"   # 1e onbewerkte frame, om de vakken af te meten

# Enkel de DJI Fly-icoontjes zwart maken: (x1, y1, x2, y2) als fractie van breedte/hoogte
OVERLAY_VAKKEN = [
    (0.00, 0.02, 0.19, 0.10),   # home-icoon + "N Mode"
    (0.60, 0.00, 1.00, 0.10),   # batterij, tijd, signaal
    (0.00, 0.38, 0.06, 0.62),   # focus- en opstijg-icoon links
]
TOON_MASKER = True              # False = overlay niet maskeren

# Vensters passend op het scherm tonen (anders snijdt Windows-schaling het beeld af)
_imshow, _vensters = cv2.imshow, set()


def _imshow_passend(naam, frame):
    if naam not in _vensters:
        h, w = frame.shape[:2]
        s = min(1280 / w, 720 / h, 1)
        cv2.namedWindow(naam, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.resizeWindow(naam, int(w * s), int(h * s))
        _vensters.add(naam)
    _imshow(naam, frame)


cv2.imshow = _imshow_passend


class _Masker:
    """Gedraagt zich als een VideoCapture, maar maakt de overlay zwart."""
    def __init__(self, cap):
        self.cap, self.eerste = cap, True

    def read(self):
        ok, f = self.cap.read()
        if ok and self.eerste:
            cv2.imwrite(RAW_FRAME, f)
            print(f"Capture: {f.shape[1]}x{f.shape[0]}, ruwe frame opgeslagen in {RAW_FRAME}")
            self.eerste = False
        if ok and TOON_MASKER:
            h, w = f.shape[:2]
            for x1, y1, x2, y2 in OVERLAY_VAKKEN:
                f[int(h * y1):int(h * y2), int(w * x1):int(w * x2)] = 0
        return ok, f

    def __getattr__(self, naam):  # get(), release(), ... gewoon doorgeven
        return getattr(self.cap, naam)


def open_bron(standaard):
    """Opent VIDEO_SOURCE (bestand of camera-index), anders de standaardbron.
    Geeft (cap, is_afbeelding) terug."""
    src = os.getenv("VIDEO_SOURCE", standaard)
    if src.isdigit():  # USB-capture / camera
        cap = cv2.VideoCapture(int(src), cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        if cap.isOpened():
            return _Masker(cap), False
    else:
        cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise SystemExit(f"Kan bron niet openen: {src}")
    return cap, src.lower().endswith(IMG_EXT)