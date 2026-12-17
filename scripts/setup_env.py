"""Environment setup script for the Neuralese Translator project.

Checks dependencies, installs missing packages, and verifies GPU availability.
Run with: C:/.venv/Scripts/python.exe scripts/setup_env.py
"""

from __future__ import annotations

import subprocess
import sys
import os
from pathlib import Path

REQUIRED_PACKAGES = [
    "torch",
    "transformers",
    "accelerate",
    "datasets",
    "numpy",
    "scikit-learn",
    "tqdm",
    "huggingface_hub",
]

OPTIONAL_PACKAGES = [
    "jupyter",
    "jupyterlab",
    "streamlit",
    "gradio",
    "bitsandbytes",
    "einops",
]


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    print(f"[RUN] {' '.join(cmd)}")
    return subprocess.run(cmd, check=check)


def check_package(package: str) -> bool:
    """Check if a Python package is installed."""
    try:
        __import__(package)
        return True
    except ImportError:
        return False


def install_package(package: str) -> None:
    """Install a package via pip."""
    run([sys.executable, "-m", "pip", "install", package])


def check_gpu() -> None:
    """Check CUDA/GPU availability."""
    try:
        import torch

        if torch.cuda.is_available():
            print(f"[GPU] CUDA available: {torch.cuda.get_device_name(0)}")
            print(f"[GPU] CUDA version: {torch.version.cuda}")
        else:
            print("[GPU] CUDA not available — running on CPU only.")
            print("[GPU] For Nemotron models, use Google Colab or Kaggle free GPU.")
    except ImportError:
        print("[GPU] torch not installed — cannot check GPU.")


def check_hf_token() -> None:
    """Check for Hugging Face token."""
    token = os.environ.get("HF_TOKEN")
    env_file = Path("local-secrets/.env")
    if token:
        print("[HF] HF_TOKEN environment variable is set.")
    elif env_file.exists():
        print(f"[HF] Found {env_file} — ensure it contains HF_TOKEN.")
    else:
        print("[HF] WARNING: No HF_TOKEN found.")
        print("[HF]   Set it: $env:HF_TOKEN='your_token'")
        print("[HF]   Or create local-secrets/.env with HF_TOKEN=your_token")


def main() -> None:
    print("=" * 60)
    print("Neuralese Translator — Environment Setup")
    print("=" * 60)

    print("\n[1/4] Checking required packages...")
    missing = []
    for pkg in REQUIRED_PACKAGES:
        if check_package(pkg):
            print(f"  [OK] {pkg}")
        else:
            print(f"  [MISSING] {pkg}")
            missing.append(pkg)

    if missing:
        print(f"\n[INSTALL] Installing {len(missing)} missing packages...")
        for pkg in missing:
            install_package(pkg)
    else:
        print("\n[OK] All required packages installed.")

    print("\n[2/4] Checking optional packages...")
    for pkg in OPTIONAL_PACKAGES:
        if check_package(pkg):
            print(f"  [OK] {pkg}")
        else:
            print(f"  [OPTIONAL] {pkg} not installed (install if needed)")

    print("\n[3/4] Checking GPU availability...")
    check_gpu()

    print("\n[4/4] Checking Hugging Face token...")
    check_hf_token()

    print("\n" + "=" * 60)
    print("Setup complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()
