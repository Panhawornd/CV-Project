# Khmer OCR workspace

This local interface accepts a handwritten line image and returns a transcription from the fine-tuned KhmerClipper TrOCR checkpoint. Images are processed locally; the interface does not save them as prediction files.

## Start

From `D:\CV-Lab`, install the project dependencies and the interface dependency if needed, then start the app:

```powershell
.\Project\.venv\Scripts\python.exe -m pip install -r .\Project\requirements-ocr.txt
.\Project\.venv\Scripts\python.exe -m pip install -r .\Project\interface\requirements.txt
.\Project\.venv\Scripts\python.exe .\Project\interface\app.py
```

The app opens at `http://127.0.0.1:7860`. It loads the model on the first recognition request and reuses it for later requests.

The interface checks these checkpoint locations:

- `Project/outputs/trocr-checkpoints/trocr-khmerclipper-khmer-hw-only/`
- `Project/outputs/trocr-checkpoint/trocr-checkpoint/`
- `Project/outputs/trocr-checkpoint/`

The checkpoint folder must contain `model.safetensors`. Set `TROCR_CHECKPOINT_DIR` before starting the app to use another local folder.

## Structure

- `app.py` starts the local server.
- `ocr_interface/theme.py` defines the workspace color and spacing tokens.
- `ocr_interface/settings.py` defines checkpoint lookup and inference settings.
- `ocr_interface/model_runtime.py` selects the device and loads the model once.
- `ocr_interface/recognizer.py` preprocesses an image and decodes its transcription.
- `ocr_interface/ui.py` defines the Gradio layout and connects its actions.

The interface uses Gradio 6 and Hugging Face Hub 2 to stay compatible with the project's Transformers 5 installation.
