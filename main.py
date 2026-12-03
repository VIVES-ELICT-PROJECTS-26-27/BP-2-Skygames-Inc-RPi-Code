import os
import sys
import subprocess
from pathlib import Path

MODELS_DIR = Path(__file__).parent / "DetectieModellen"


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


def choose_script():
    scripts = sorted(MODELS_DIR.glob("*.py")) # lijst van detectiescripts
    print()
    for i, s in enumerate(scripts, 1):
        print(f"  {i}. {s.stem}")
    print("  0. Stoppen")
    while True:
        keuze = input("Kies een model: ").strip()
        if keuze == "0":
            return None
        if keuze.isdigit() and 1 <= int(keuze) <= len(scripts):
            return scripts[int(keuze) - 1]
        print("Ongeldige keuze.")


def main():
    device = setup_gpu()
    env = {**os.environ, "DETECT_DEVICE": device}
    if device != "cpu":
        env["CUDA_VISIBLE_DEVICES"] = "0"

    while script := choose_script():
        print(f"\n> {script.name} starten...\n")
        try:
            subprocess.run([sys.executable, script.name], cwd=MODELS_DIR, env=env)
        except KeyboardInterrupt:
            print("\nGestopt, terug naar menu.")


if __name__ == "__main__":
    main()