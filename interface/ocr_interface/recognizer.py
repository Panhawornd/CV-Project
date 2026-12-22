"""Image preprocessing and text generation for one handwritten line."""

from __future__ import annotations

from dataclasses import dataclass

import torch
from PIL import Image

from .settings import BEAM_WIDTH, MAX_LENGTH
from khmer_ocr.metrics import normalize_text
from .model_runtime import load_runtime


@dataclass(frozen=True)
class RecognitionResult:
    text: str
    device: str


def clean_prediction(text: str) -> str:
    text = normalize_text(text).replace("\ufeff", "")
    return " ".join(text.split())


def recognize_image(image: Image.Image | None) -> RecognitionResult:
    if image is None:
        raise ValueError("Upload a handwritten line image to begin.")

    runtime = load_runtime()
    pixel_values = runtime.processor(
        images=image.convert("RGB"),
        return_tensors="pt",
    ).pixel_values.to(runtime.device)

    with torch.inference_mode():
        generated = runtime.model.generate(
            pixel_values,
            max_length=MAX_LENGTH,
            num_beams=BEAM_WIDTH,
            no_repeat_ngram_size=0,
            early_stopping=False,
            length_penalty=1.0,
        )

    prediction = clean_prediction(
        runtime.processor.tokenizer.decode(
            generated[0].cpu().tolist(),
            skip_special_tokens=True,
        )
    )
    if not prediction:
        prediction = "No text recognized."

    device_label = {"cuda": "CUDA", "mps": "MPS", "cpu": "CPU"}[runtime.device.type]
    return RecognitionResult(text=prediction, device=device_label)
