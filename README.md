# Khmer handwritten OCR

This project compares two ways to recognize handwritten Khmer lines. Netra-OCR is used zero-shot: it was trained on printed Khmer and is not fine-tuned here. The CRNN is trained on the handwritten training split, starting from random weights. Validation and test writers are held out from training.

## Project files

```text
Project/
|-- data/raw/khmer_hw_ocr_v1.0_gold/   Course dataset and split manifests
|-- notebooks/
|   |-- netra_baseline.ipynb           Netra-OCR baseline
|   |-- crnn_ctc.ipynb                 CRNN training and comparison
|   `-- trocr_finetune.ipynb           TrOCR-base pre-training and fine-tuning
|-- src/khmer_ocr/
|   |-- __init__.py
|   |-- metrics.py                     Unicode normalization and evaluation
|   `-- trocr/                         TrOCR data, tokenizer, model, and training code
|-- outputs/
|   |-- crnn-checkpoints/              Initial and fine-tuned weights
|   |-- crnn-figures/                  Training and validation graphs
|   |-- crnn-predictions/              CRNN predictions, metrics, and histories
|   |-- predictions/                   Netra predictions
|   |-- trocr-checkpoints/             TrOCR stage-1 and stage-2 weights
|   |-- trocr-figures/                 TrOCR training graph
|   `-- trocr-predictions/             TrOCR predictions
|-- requirements-ocr.txt
|-- requirements-trocr.txt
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
3. Run [`notebooks/trocr_finetune.ipynb`](notebooks/trocr_finetune.ipynb) to train TrOCR. It was run on a Kaggle T4 GPU and takes about 6.6 hours; its packages are in `requirements-trocr.txt`.

The CRNN notebook uses 64-pixel lines for its initial model. It loads the saved checkpoint when both the checkpoint and its training history are present; otherwise, it trains the initial model from random weights. It then fine-tunes on 80-pixel lines with mild training-only augmentation. Set `TRAIN_INITIAL_MODEL = True` in the setup cell to train the initial model again.

The best checkpoint is selected using greedy validation CER. Final CRNN validation and test predictions use prefix beam decoding with width 10 and top 20. The fine-tuned weights are saved to `outputs/crnn-checkpoints/crnn_ctc_best.pt`; the initial weights are saved to `outputs/crnn-checkpoints/crnn_ctc_initial_best.pt`.

## CER results

These scores are from the saved notebook run. The CRNN checkpoint is selected by greedy validation CER; the final CRNN predictions use prefix beam decoding. CER uses NFC-normalized Unicode code points.

The CRNN notebook's introductory text also lists 20.28% greedy and 20.12% beam CER. Those figures do not match the saved history and metric files for the run below, which report 19.06% and 18.90%, respectively.

| Split | Model | Decoder | CER |
| --- | --- | --- | ---: |
| Validation | Netra-OCR | Default | 51.75% |
| Validation | CRNN initial, 64 px | Greedy | 25.19% |
| Validation | CRNN fine-tuned, 80 px | Best greedy checkpoint, epoch 39 | 19.06% |
| Validation | CRNN fine-tuned, 80 px | Prefix beam, width 10, top 20 | 18.90% |
| Validation | TrOCR-base, pre-trained and fine-tuned | Best greedy checkpoint, epoch 20 | 14.05% |
| Test | Netra-OCR | Default | 50.92% |
| Test | CRNN fine-tuned, 80 px | Prefix beam, width 10, top 20 | 23.66% |

The test scores are reported separately and were not used to select the model. The evaluator also reports whitespace-token WER and exact-line accuracy.

### CER by script

| Split | Model and decoder | Khmer | Latin | Mixed | Other |
| --- | --- | ---: | ---: | ---: | ---: |
| Validation | Netra-OCR, default | 51.76% | — | — | 44.44% |
| Validation | CRNN initial, greedy | 25.11% | — | — | 77.78% |
| Validation | CRNN fine-tuned, prefix beam | 18.85% | — | — | 55.56% |
| Test | Netra-OCR, default | 50.81% | — | 62.86% | — |
| Test | CRNN fine-tuned, prefix beam | 23.67% | — | 22.86% | — |

An em dash means that split has no lines with that script label.

## TrOCR

TrOCR-base starts from Microsoft's English handwriting weights, with a new 281-token Khmer and Latin character vocabulary. It is trained for 5 epochs on 39,424 printed lines, then for 20 epochs on 3,917 handwritten lines. Unlike the CRNN, it uses extra public data:

- [Thareah/khmer-handwriting](https://huggingface.co/datasets/Thareah/khmer-handwriting) (MIT): 2,311 handwritten training lines
- [Chanrith123333/khmer_english_ocr_image_line](https://huggingface.co/datasets/Chanrith123333/khmer_english_ocr_image_line) (CC BY 4.0): printed lines
- [KimkosalYon/khmer-ocr-200k-siemreap-arial](https://huggingface.co/datasets/KimkosalYon/khmer-ocr-200k-siemreap-arial) (MIT): printed lines

| Model | Stage 1 | Stage 2 augmentation | Best greedy validation CER |
| --- | --- | --- | ---: |
| TrOCR-small | None | Light | 82.17% |
| TrOCR-small | 2 epochs | Light | 23.6% |
| TrOCR-small | 2 epochs | Strong | 22.50% |
| TrOCR-base | 5 epochs | Strong | 14.05% |

The last run changed both the model size and the length of stage 1, so the gain cannot be credited to model size alone. TrOCR has not been evaluated on the test split yet.

## Saved files

Netra's validation and test predictions are saved under `outputs/predictions/` as `netra_val_predictions.csv` and `netra_test_predictions.csv`.

The CRNN notebook saves its predictions, training histories, and validation metrics under `outputs/crnn-predictions/`. Validation metrics are written as JSON and CSV. Training and comparison graphs are saved under `outputs/crnn-figures/`. When the test cell runs, it also writes `crnn_test_predictions.csv` and `crnn_test_metrics.json`.

## Test evaluation

The Netra and CRNN notebooks currently have `RUN_FINAL_TEST = True`, so running their final cells evaluates the test split. Set it to `False` while choosing models or decoders, then switch it back to `True` for the final comparison. Do not use test scores to guide model changes.
