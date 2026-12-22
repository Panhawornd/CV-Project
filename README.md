# Khmer handwritten OCR

This project compares five approaches to recognizing handwritten Khmer lines on the course dataset. Validation and test writers are held out from training.

## Models

- **Netra-OCR:** a pretrained line recognizer used zero-shot, without fine-tuning on this dataset.
- **CNN + CTC:** a fully convolutional recognizer with dilated 1-D convolutions and no recurrent layer. It starts from random weights, trains first on 64-pixel lines, then fine-tunes on 80-pixel lines.
- **CRNN + CTC:** a convolutional and recurrent recognizer trained from random weights, with an initial 64-pixel run followed by fine-tuning on 80-pixel lines.
- **KhmerClipper TrOCR:** a pretrained TrOCR-base model that reads Khmer and English. The project evaluates it before and after fine-tuning on the course training lines.
- **Chakkhu:** its notebook includes an optional zero-shot run of the official pretrained model and separately trains a CNN + Transformer encoder + CTC recognizer from random weights. The scratch-trained recognizer is inspired by the published architecture; it does not use or fine-tune the official weights.

The [evaluation notebook](notebooks/evaluation.ipynb) recalculates metrics from saved prediction CSVs with the shared evaluator in [metrics.py](src/khmer_ocr/metrics.py). Its Chakkhu-style row is recorded manually because that notebook does not export prediction CSVs for the shared evaluator. The optional official Chakkhu zero-shot run is separate and is not included in that consolidated report.

## Project files

```text
Project/
|-- data/raw/khmer_hw_ocr_v1.0_gold/   Course dataset and split manifests
|-- notebooks/
|   |-- netra_baseline.ipynb           Netra-OCR baseline
|   |-- cnn_ctc.ipynb                  CNN + CTC
|   |-- crnn_ctc.ipynb                 CRNN + CTC
|   |-- trocr_finetune.ipynb           TrOCR fine-tuning
|   |-- Chakkhu_Khmer_OCR.ipynb        Chakkhu-style CTC experiment
|   `-- evaluation.ipynb               Combined evaluation and CER charts
|-- interface/
|   |-- app.py                         Local TrOCR image-recognition interface
|   |-- ocr_interface/                 UI, theme, model runtime, recognition
|   |-- requirements.txt               Interface dependencies
|   `-- README.md                      Interface setup and launch
|-- src/khmer_ocr/                     Shared metric functions
|-- outputs/
|   |-- cnn-checkpoint/                CNN checkpoints
|   |-- cnn-figures/                   CNN graphs
|   |-- cnn-predictions/               CNN predictions, metrics, histories
|   |-- crnn-checkpoints/              CRNN checkpoints
|   |-- crnn-figures/                  CRNN graphs
|   |-- crnn-predictions/              CRNN predictions, metrics, histories
|   |-- predictions/                   Netra predictions
|   |-- trocr-checkpoint/              TrOCR checkpoint
|   |-- trocr-figures/                 TrOCR graphs
|   |-- trocr-predictions/             TrOCR predictions and metrics
|   `-- evaluation/                    Combined metrics and charts
|-- requirements-ocr.txt
`-- README.md
```

The dataset is for this course only. Do not upload or redistribute it.

## Set up

Use Python 3.12. The requirements install the CUDA 12.6 PyTorch build used for this project; PyTorch uses CUDA when available. Netra-OCR requires Pillow below version 11.

From the project root, create the environment and install dependencies:

```powershell
$python312 = "$env:LOCALAPPDATA/Programs/Python/Python312/python.exe"
& $python312 -m venv ./Project/.venv
./Project/.venv/Scripts/python.exe -m pip install --upgrade pip
./Project/.venv/Scripts/python.exe -m pip install -r ./Project/requirements-ocr.txt
```

## Run the notebooks

1. Run [Netra-OCR](notebooks/netra_baseline.ipynb) to create its zero-shot validation and test predictions.
2. Run [CNN + CTC](notebooks/cnn_ctc.ipynb) for the initial and fine-tuned CNN models.
3. Run [CRNN + CTC](notebooks/crnn_ctc.ipynb) for the initial and fine-tuned recurrent models.
4. Run [TrOCR fine-tuning](notebooks/trocr_finetune.ipynb) to evaluate KhmerClipper and fine-tune it. The notebook can load a saved checkpoint; use its retraining setting to start a new run.
5. Run the [Chakkhu-style experiment](notebooks/Chakkhu_Khmer_OCR.ipynb) for its scratch-trained model.
6. Run [combined evaluation](notebooks/evaluation.ipynb) after prediction CSVs are available. It calculates metrics and writes separate baseline, fine-tuned, validation/test, and script-category CER charts.

For CNN and CRNN, validation CER selects checkpoints. Their final comparison predictions use CTC prefix beam search with width 10 and top 20. TrOCR uses prefix beam search with width 4. Test scores are reported after model and decoder choices are fixed.

## Local OCR interface

The Python interface uses Gradio Blocks for image upload, transcription, and a compact VS Code-style workspace. It loads the fine-tuned KhmerClipper checkpoint from `outputs/` and processes uploaded images locally. Run the setup and launch commands in [interface/README.md](interface/README.md). The checkpoint is not included in Git; place it in one of the listed local checkpoint folders.

## CER results

These values come from the saved evaluation report. Shared CER uses NFC-normalized Unicode code points. A dash means no prediction file for that stage and split was included.

| Model and stage | Decoder | Validation CER | Test CER |
| --- | --- | ---: | ---: |
| Netra-OCR, zero-shot | Default | 51.75% | 50.92% |
| CNN + CTC, initial 64 px | Greedy | 24.44% | - |
| CNN + CTC, fine-tuned 80 px | Prefix beam, width 10, top 20 | 17.32% | 20.02% |
| CRNN + CTC, initial 64 px | Greedy | 25.19% | - |
| CRNN + CTC, fine-tuned 80 px | Prefix beam, width 10, top 20 | 18.90% | 23.66% |
| KhmerClipper TrOCR, before fine-tuning | Greedy | 17.79% | - |
| KhmerClipper TrOCR, fine-tuned | Prefix beam, width 4 | 9.29% | 9.73% |
| Chakkhu-style CTC, scratch-trained | Greedy | 50.06%* | 54.12%* |

* Chakkhu-style CER uses Unicode grapheme clusters, so it is not directly comparable with the shared code-point CER. This result is for a local architecture-inspired model, not the official pretrained Chakkhu model.

The test split was not used to choose checkpoints or decoders. Full metrics are in outputs/evaluation/evaluation_metrics.json.

### Final-model WER and exact-line accuracy

| Model | Validation WER | Validation exact lines | Test WER | Test exact lines |
| --- | ---: | ---: | ---: | ---: |
| Netra-OCR, zero-shot | 163.89% | 0.00% | 155.88% | 1.38% |
| CNN + CTC, fine-tuned | 76.79% | 5.67% | 86.90% | 6.45% |
| CRNN + CTC, fine-tuned | 83.13% | 3.61% | 88.63% | 4.15% |
| KhmerClipper TrOCR, fine-tuned | 48.81% | 37.63% | 58.77% | 28.11% |

WER can exceed 100% when insertions outnumber reference words. Chakkhu-style WER and exact-line accuracy are not in the shared report.

### CER by script category

| Split | Model and stage | Khmer | Mixed | Other |
| --- | --- | ---: | ---: | ---: |
| Validation | Netra-OCR, zero-shot | 51.76% | - | 44.44% |
| Validation | CNN + CTC, initial | 24.36% | - | 77.78% |
| Validation | CNN + CTC, fine-tuned | 17.30% | - | 33.33% |
| Validation | CRNN + CTC, initial | 25.11% | - | 77.78% |
| Validation | CRNN + CTC, fine-tuned | 18.85% | - | 55.56% |
| Validation | KhmerClipper TrOCR, before fine-tuning | 17.78% | - | 22.22% |
| Validation | KhmerClipper TrOCR, fine-tuned | 9.29% | - | 11.11% |
| Test | Netra-OCR, zero-shot | 50.81% | 62.86% | - |
| Test | CNN + CTC, fine-tuned | 20.02% | 20.00% | - |
| Test | CRNN + CTC, fine-tuned | 23.67% | 22.86% | - |
| Test | KhmerClipper TrOCR, fine-tuned | 9.79% | 4.29% | - |
| Test | Chakkhu-style CTC, scratch-trained* | 53.99% | 66.67% | - |

The script table includes only labels present in each split. Chakkhu-style values are grapheme-based.

## Saved files

Prediction CSVs are saved in the model prediction folders under outputs/. CNN and CRNN also save checkpoints and training histories. TrOCR saves predictions and metrics under outputs/trocr-predictions/ and its checkpoint under outputs/trocr-checkpoint/.

The evaluation notebook writes the combined report and charts to outputs/evaluation/. It reads predictions and does not train models or load a checkpoint.
