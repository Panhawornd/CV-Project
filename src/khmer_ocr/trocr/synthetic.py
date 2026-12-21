"""
Download a SUBSET of printed / synthetic Khmer line datasets for pre-training.

Recipe from the course resource list: pre-train on printed/synthetic lines first,
then fine-tune on real handwriting (mixing them together did not help).

Sources (streamed, so the full datasets are never downloaded):
* Chanrith123333/khmer_english_ocr_image_line  (CC BY 4.0)  Khmer + English lines
* KimkosalYon/khmer-ocr-200k-siemreap-arial    (MIT)        natural Khmer sentences

Run from src/:  python -m khmer_ocr.trocr.synthetic --per_source 20000
Output: data/raw/synthetic/<source>/*.png + data/raw/synthetic/metadata.csv
"""
import argparse
import os

import pandas as pd

from .data import ROOT, clean_text, script_of

SOURCES = {
    "chanrith": "Chanrith123333/khmer_english_ocr_image_line",
    "kimkosal": "KimkosalYon/khmer-ocr-200k-siemreap-arial",
}
OUT_DIR = os.path.join(ROOT, "data", "raw", "synthetic")


def download(per_source=20000, seed=42, shuffle_buffer=5000, out_dir=OUT_DIR):
    from datasets import load_dataset

    rows = []
    for short, name in SOURCES.items():
        folder = os.path.join(out_dir, short)
        os.makedirs(folder, exist_ok=True)
        ds = load_dataset(name, split="train", streaming=True).shuffle(seed=seed, buffer_size=shuffle_buffer)
        n = 0
        for ex in ds:
            text = clean_text(ex["text"])
            if not text or len(text) > 120:
                continue
            path = os.path.join(folder, f"{short}_{n:06d}.png")
            ex["image"].convert("RGB").save(path)
            rows.append({"line_id": f"{short}_{n:06d}", "image_path": os.path.relpath(path, ROOT),
                         "text": text, "script": script_of(text), "source": short})
            n += 1
            if n % 2000 == 0:
                print(f"{short}: {n}/{per_source}", flush=True)
            if n >= per_source:
                break
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out_dir, "metadata.csv"), index=False, encoding="utf-8")
    print("saved", len(df), "lines to", out_dir)
    return df


def load_synthetic(out_dir=OUT_DIR, drop_unknown=True):
    """Load the downloaded subset. Lines with characters outside our vocabulary
    (accented Latin letters, invisible joiners, ...) are dropped."""
    df = pd.read_csv(os.path.join(out_dir, "metadata.csv"), encoding="utf-8", keep_default_na=False)
    df["image_path"] = df["image_path"].map(lambda p: os.path.join(ROOT, p))
    df["image"] = None
    if drop_unknown:
        from .tokenizer import CharTokenizer
        vocab = CharTokenizer().stoi
        ok = df["text"].map(lambda t: len(t) > 0 and all(ch in vocab for ch in t))
        print(f"synthetic lines: {len(df)} downloaded, {(~ok).sum()} dropped (unknown characters), {ok.sum()} kept")
        df = df[ok].reset_index(drop=True)
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--per_source", type=int, default=20000)
    download(ap.parse_args().per_source)
