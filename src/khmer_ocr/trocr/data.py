"""
Data loading and cleaning.

Sources
-------
* class   : CADT class dataset khmer_hw_ocr_v1.0_gold (train / val / test, split by writer)
            -> local folder data/raw/khmer_hw_ocr_v1.0_gold (NOT in git: course rules)
* thareah : Thareah/khmer-handwriting on Hugging Face (MIT licence), one handwritten
            line per image, split by page (train 2,311 / validation 291 / test 289)

Every label is cleaned the same way (NFC, no zero-width spaces, single spaces),
as the dataset guideline requires.
"""
import os
import random
from pathlib import Path

import pandas as pd
import torch
from PIL import Image, ImageEnhance, ImageFilter, ImageStat
from torch.utils.data import Dataset

from ..metrics import normalize_text

ROOT = str(Path(__file__).resolve().parents[3])       # project folder
CLASS_DIR = os.path.join(ROOT, "data", "raw", "khmer_hw_ocr_v1.0_gold")


def clean_text(text):
    """Shared normalization (NFC, no U+200B), plus no BOM and collapsed spaces."""
    text = "" if text is None else str(text)
    return " ".join(normalize_text(text).replace("\ufeff", "").split())


def script_of(text):
    """khmer / latin / mixed / other, from the characters in the text."""
    has_km = any("ក" <= c <= "៿" or "᧠" <= c <= "᧿" for c in text)
    has_lat = any(c.isascii() and c.isalpha() for c in text)
    if has_km and has_lat:
        return "mixed"
    if has_km:
        return "khmer"
    if has_lat:
        return "latin"
    return "other"


def load_class_split(split, data_dir=CLASS_DIR):
    """
    One split ("train", "val", "test") of the class dataset as a DataFrame:
    line_id, image_path, text, script, legibility, page_id, writer_id, source
    """
    df = pd.read_csv(os.path.join(data_dir, split, "metadata.csv"), encoding="utf-8")
    df["text"] = df["text"].map(clean_text)
    df["image_path"] = df["file_name"].map(lambda f: os.path.join(data_dir, split, f))
    df["line_id"] = df["file_name"].str.replace(".png", "", regex=False)
    df["image"] = None
    df["source"] = "class"
    return df


def load_thareah(split):
    """One split ("train", "validation", "test") of Thareah/khmer-handwriting."""
    from datasets import load_dataset

    ds = load_dataset("Thareah/khmer-handwriting", split=split)
    df = pd.DataFrame({"image": list(ds["image"]), "text": [clean_text(t) for t in ds["text"]]})
    df["line_id"] = [f"thareah_{split}_{i:05d}" for i in range(len(df))]
    df["image_path"] = None
    df["script"] = df["text"].map(script_of)
    df["source"] = "thareah"
    return df


def open_image(row):
    """RGB PIL image of one row (from a file path or an in-memory image)."""
    img = row.get("image")
    if not isinstance(img, Image.Image):          # None / NaN -> read from disk
        img = Image.open(row["image_path"])
    return img.convert("RGB")


def augment(img):
    """Light, label-safe augmentation: small rotation, blur and contrast changes."""
    if random.random() < 0.5:
        img = img.rotate(random.uniform(-2, 2), expand=True, fillcolor=(255, 255, 255))
    if random.random() < 0.3:
        img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0.3, 1.0)))
    if random.random() < 0.3:
        img = ImageEnhance.Contrast(img).enhance(random.uniform(0.7, 1.4))
    return img


def _paper_color(img):
    """Background colour of a line image (median pixel: most pixels are paper)."""
    return tuple(int(v) for v in ImageStat.Stat(img).median)


def augment_strong(img):
    """
    Stronger, still label-safe augmentation that imitates differences BETWEEN
    WRITERS (the val/test writers are never seen in training): slant, letter
    width/height, stroke thickness, position in the box, plus the light
    photometric changes. No flips and no cropping, so no character is lost.
    """
    bg = _paper_color(img)
    w, h = img.size
    if random.random() < 0.5:                      # slant (italic / backward)
        s = random.uniform(-0.3, 0.3)
        img = img.transform((w + int(abs(s) * h), h), Image.AFFINE,
                            (1, s, -s * h if s > 0 else 0, 0, 1, 0),
                            resample=Image.BILINEAR, fillcolor=bg)
    if random.random() < 0.5:                      # wider / narrower, taller / flatter writing
        w, h = img.size
        img = img.resize((max(8, int(w * random.uniform(0.8, 1.2))),
                          max(8, int(h * random.uniform(0.85, 1.15)))), Image.BILINEAR)
    if random.random() < 0.5:                      # small rotation
        img = img.rotate(random.uniform(-3, 3), resample=Image.BILINEAR, expand=True, fillcolor=bg)
    r = random.random()                            # pen thickness (dark ink on light paper)
    if r < 0.2:
        img = img.filter(ImageFilter.MinFilter(3))     # thicker strokes
    elif r < 0.35:
        img = img.filter(ImageFilter.MaxFilter(3))     # thinner strokes
    if random.random() < 0.5:                      # random margins = different position in the box
        w, h = img.size
        l, t = random.randint(0, h // 4), random.randint(0, h // 6)
        rr, b = random.randint(0, h // 4), random.randint(0, h // 6)
        canvas = Image.new("RGB", (w + l + rr, h + t + b), bg)
        canvas.paste(img, (l, t))
        img = canvas
    if random.random() < 0.3:
        img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0.3, 1.0)))
    if random.random() < 0.4:
        img = ImageEnhance.Contrast(img).enhance(random.uniform(0.7, 1.4))
    if random.random() < 0.3:
        img = ImageEnhance.Brightness(img).enhance(random.uniform(0.85, 1.15))
    return img


AUGMENTATIONS = {"light": augment, "strong": augment_strong}


class LineDataset(Dataset):
    """Turns rows (image + text) into model inputs (pixel_values + labels)."""

    def __init__(self, df, tokenizer, image_processor, train=False, max_len=128, aug="light"):
        self.rows = df.to_dict("records")
        self.tok, self.proc, self.train, self.max_len = tokenizer, image_processor, train, max_len
        self.augment = AUGMENTATIONS[aug]

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        row = self.rows[i]
        img = open_image(row)
        if self.train:
            img = self.augment(img)
        pixel_values = self.proc(img, return_tensors="pt").pixel_values[0]
        # labels = characters + </s>. The model itself puts <s> in front of the
        # decoder input (decoder_start_token_id), so <s> is NOT part of the labels.
        ids = self.tok.encode(row["text"], add_special=False)[: self.max_len - 1] + [self.tok.eos_id]
        return {"pixel_values": pixel_values, "labels": torch.tensor(ids)}


class Collate:
    """Batch items; pad label sequences with -100 so padding is ignored by the loss.
    (A class, not a closure, so DataLoader worker processes can use it.)"""

    def __call__(self, batch):
        pv = torch.stack([b["pixel_values"] for b in batch])
        L = max(len(b["labels"]) for b in batch)
        labels = torch.full((len(batch), L), -100, dtype=torch.long)
        for i, b in enumerate(batch):
            labels[i, : len(b["labels"])] = b["labels"]
        return {"pixel_values": pv, "labels": labels}


def make_collate(pad_id=None):
    return Collate()
