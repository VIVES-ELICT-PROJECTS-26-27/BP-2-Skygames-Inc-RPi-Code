import os
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
MODELS_DIR = ROOT / "DetectieModels"
MEDIA_DIR = ROOT / "images&videos"
MEDIA_EXT = {".mp4", ".avi", ".mov", ".mkv", ".jpg", ".jpeg", ".png"}


def setup_gpu():
    try:
        import torch
    except ImportError:
        print("PyTorch niet geïnstalleerd -> CPU")
        return "cpu"
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)} (CUDA {torch.version.cuda})")
        return "0"
    print("Geen CUDA-GPU gevonden -> CPU")
    return "cpu"

def kies(items, vraag, nul="Terug"):
    """Toont een genummerde lijst en geeft de index terug (None bij 0)."""
    print()
    for i, item in enumerate(items, 1):
        print(f"  {i}. {item}")
    print(f"  0. {nul}")
    while True:
        k = input(vraag).strip()
        if k == "0":
            return None
        if k.isdigit() and 1 <= int(k) <= len(items):
            return int(k) - 1
        print("Ongeldige keuze.")

def usb_capture_index(naam="USB3.0 Capture"):
    from pygrabber.dshow_graph import FilterGraph
    cameras = FilterGraph().get_input_devices()
    for i, c in enumerate(cameras):
        if naam in c:
            return str(i)
    print(f"'{naam}' niet gevonden: {cameras}")
    return None

def choose_source():
    files = sorted(p for p in MEDIA_DIR.rglob("*") if p.suffix.lower() in MEDIA_EXT)
    while True:
        i = kies(["Lokaal bestand (images&videos)", "USB-capture (drone)"], "Kies een bron: ", "Stoppen")
        if i is None:
            return None
        if i == 1:
            index = usb_capture_index()
            if index:
                return index
            continue
        j = kies([str(p.relative_to(MEDIA_DIR)) for p in files], "Kies een bestand: ")
        if j is not None:
            return str(files[j])

def main():
    device = setup_gpu()
    env = {**os.environ, "DETECT_DEVICE": device}
    if device != "cpu":
        env["CUDA_VISIBLE_DEVICES"] = "0"

    scripts = sorted(s for s in MODELS_DIR.glob("*.py") if not s.name.startswith("_"))
    while (source := choose_source()) is not None:
        m = kies([s.stem for s in scripts], "Kies een model: ")
        if m is None:
            continue
        env["VIDEO_SOURCE"] = source
        print(f"\n> {scripts[m].name} met bron {source}\n")
        try:
            subprocess.run([sys.executable, str(scripts[m])], cwd=ROOT, env=env)
        except KeyboardInterrupt:
            print("\nGestopt, terug naar menu.")


if __name__ == "__main__":
    main()