"""Shared paths and inference settings for the interface."""

from __future__ import annotations

import os
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

MAX_LENGTH = 128
BEAM_WIDTH = 4
GRADIO_CACHE = (300, 300)
APP_TITLE = "Khmer OCR Workspace"


def checkpoint_candidates() -> list[Path]:
    configured_path = os.environ.get("TROCR_CHECKPOINT_DIR")
    candidates: list[Path] = []
    if configured_path:
        candidates.append(Path(configured_path).expanduser())
    candidates.extend(
        [
            PROJECT_ROOT
            / "outputs"
            / "trocr-checkpoints"
            / "trocr-khmerclipper-khmer-hw-only",
            PROJECT_ROOT / "outputs" / "trocr-checkpoint" / "trocr-checkpoint",
            PROJECT_ROOT / "outputs" / "trocr-checkpoint",
        ]
    )
    return candidates


def find_checkpoint() -> Path:
    candidates = checkpoint_candidates()
    for candidate in candidates:
        if (candidate / "model.safetensors").is_file():
            return candidate.resolve()
    expected = "\n".join(f"  - {path}" for path in candidates)
    raise FileNotFoundError(
        "Fine-tuned TrOCR checkpoint not found. Expected model.safetensors in one of:\n"
        f"{expected}\nSet TROCR_CHECKPOINT_DIR to the checkpoint folder if it is stored elsewhere."
    )
