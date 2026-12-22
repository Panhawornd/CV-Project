"""Load and cache the fine-tuned TrOCR runtime."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import torch
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

from .settings import find_checkpoint


LOGGER = logging.getLogger("khmer_ocr.interface")


@dataclass(frozen=True)
class ModelRuntime:
    processor: TrOCRProcessor
    model: VisionEncoderDecoderModel
    device: torch.device
    checkpoint_path: Path


def select_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


@lru_cache(maxsize=1)
def load_runtime() -> ModelRuntime:
    checkpoint_path = find_checkpoint()
    device = select_device()
    LOGGER.info("Loading fine-tuned TrOCR from %s on %s", checkpoint_path, device)

    processor = TrOCRProcessor.from_pretrained(
        checkpoint_path,
        local_files_only=True,
    )
    model = VisionEncoderDecoderModel.from_pretrained(
        checkpoint_path,
        local_files_only=True,
    )
    model.to(device)
    model.eval()

    return ModelRuntime(
        processor=processor,
        model=model,
        device=device,
        checkpoint_path=checkpoint_path,
    )
