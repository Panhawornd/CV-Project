# Khmer handwritten OCR

This project compares two ways to recognize handwritten Khmer lines. Netra-OCR is used zero-shot: it was trained on printed Khmer and is not fine-tuned here. The CRNN is trained on the handwritten training split, starting from random weights. Validation and test writers are held out from training.

## Project files

```text
Project/
|-- data/raw/khmer_hw_ocr_v1.0_gold/   Course dataset and split manifests
|-- notebooks/
|   |-- netra_baseline.ipynb           Netra-OCR baseline
|   `-- crnn_ctc.ipynb                 CRNN training and comparison
|-- src/khmer_ocr/
|   |-- __init__.py
|   `-- metrics.py                     Unicode normalization and evaluation
|-- outputs/
|   |-- crnn-checkpoints/              Initial and fine-tuned weights
|   |-- crnn-figures/                  Training and validation graphs
|   |-- crnn-predictions/              CRNN predictions, metrics, and histories
|   `-- predictions/                   Netra predictions
|-- requirements-ocr.txt
`-- README.md
```

The dataset is for this course only. Do not upload or redistribute it.

## Set up

Use Python 3.12. Netra-OCR requires Pillow below version 11, and the requirements install the CUDA 12.6 PyTorch build used for this project. The CRNN notebook uses CUDA when available and falls back to CPU.

From `D:\CV-Lab`, create the project environment and install the dependencies:

```powershell
$python312 = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
& $python312 -m venv .\Project\.venv
.\Project\.venv\Scripts\python.exe -m pip install --upgrade pip
.\Project\.venv\Scripts\python.exe -m pip install -r .\Project\requirements-ocr.txt
```

## Run the notebooks

1. Run [`notebooks/netra_baseline.ipynb`](notebooks/netra_baseline.ipynb) to create Netra's validation predictions.
2. Run [`notebooks/crnn_ctc.ipynb`](notebooks/crnn_ctc.ipynb) to train and compare the CRNN.

The CRNN notebook uses 64-pixel lines for its initial model. It loads the saved checkpoint when both the checkpoint and its training history are present; otherwise, it trains the initial model from random weights. It then fine-tunes on 80-pixel lines with mild training-only augmentation. Set `TRAIN_INITIAL_MODEL = True` in the setup cell to train the initial model again.

The best checkpoint is selected using greedy validation CER. Final CRNN validation and test predictions use prefix beam decoding with width 10 and top 20. The fine-tuned weights are saved to `outputs/crnn-checkpoints/crnn_ctc_best.pt`; the initial weights are saved to `outputs/crnn-checkpoints/crnn_ctc_initial_best.pt`.

## Validation results

The selected 80-pixel setup reached 20.28% validation CER with greedy decoding and 20.12% with prefix beam decoding. These are validation scores, not test scores. CER uses NFC-normalized Unicode code points. The evaluator also reports whitespace-token WER, exact-line accuracy, and CER by script label.

## Saved files

Netra's validation and test predictions are saved under `outputs/predictions/` as `netra_val_predictions.csv` and `netra_test_predictions.csv`.

The CRNN notebook saves its predictions, training histories, and validation metrics under `outputs/crnn-predictions/`. Validation metrics are written as JSON and CSV. Training and comparison graphs are saved under `outputs/crnn-figures/`. When the test cell runs, it also writes `crnn_test_predictions.csv` and `crnn_test_metrics.json`.

## Test evaluation

Both notebooks currently have `RUN_FINAL_TEST = True`, so running their final cells evaluates the test split. Set it to `False` while choosing models or decoders, then switch it back to `True` for the final comparison. Do not use test scores to guide model changes.
