"""Gedeelde helper: device en videobron die main.py doorgeeft via env-variabelen."""
import os
from pathlib import Path
import cv2

HERE = Path(__file__).parent              # map met de modelbestanden (.pt / .xml)
DEVICE = os.getenv("DETECT_DEVICE", "cpu")
HALF = DEVICE != "cpu"                    # FP16 op de GPU = sneller
IMG_EXT = (".jpg", ".jpeg", ".png")

# DJI Fly-overlay zwart maken op het capture-beeld (fracties van breedte/hoogte)
OVERLAY_TOP = 0.16    # bovenste balk: N Mode, meldingen, batterij, signaal
OVERLAY_LEFT = 0.07   # linkse kolom: home-, focus- en opstijg-icoontjes


class _Masker:
    """Gedraagt zich als een VideoCapture, maar maakt de overlay zwart."""
    def __init__(self, cap):
        self.cap = cap

    def read(self):
        ok, f = self.cap.read()
        if ok:
            h, w = f.shape[:2]
            f[:int(h * OVERLAY_TOP)] = 0
            f[:, :int(w * OVERLAY_LEFT)] = 0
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