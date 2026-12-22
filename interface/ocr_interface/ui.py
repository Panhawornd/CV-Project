"""Compose the OCR workspace and connect its actions."""

from __future__ import annotations

import logging

import gradio as gr
from PIL import Image

from .recognizer import recognize_image
from .settings import APP_TITLE, BEAM_WIDTH, GRADIO_CACHE


LOGGER = logging.getLogger("khmer_ocr.interface")


def run_recognition(image: Image.Image | None) -> str:
    try:
        result = recognize_image(image)
    except (FileNotFoundError, ValueError) as error:
        raise gr.Error(str(error)) from error
    except Exception as error:
        LOGGER.exception("OCR inference failed")
        raise gr.Error("Could not run OCR. Check the interface terminal for details.") from error

    return result.text


def reset_workspace() -> tuple[None, str]:
    return None, ""


def build_app() -> gr.Blocks:
    with gr.Blocks(
        title=APP_TITLE,
        analytics_enabled=False,
        delete_cache=GRADIO_CACHE,
        fill_height=True,
        fill_width=True,
    ) as app:
        with gr.Column(elem_id="ide-shell"):
            with gr.Row(elem_id="titlebar", equal_height=True):
                gr.HTML(
                    """<div class="app-brand">
                        <div class="window-controls" aria-label="Window controls">
                            <span class="window-dot dot-close"></span>
                            <span class="window-dot dot-minimize"></span>
                            <span class="window-dot dot-maximize"></span>
                        </div>
                        <span class="app-name">Khmer Handwritten OCR</span>
                    </div>""",
                    elem_id="titlebar-brand",
                    scale=0,
                    min_width=210,
                )
                gr.Textbox(
                    label="Selected model",
                    show_label=False,
                    value="KhmerClipper TrOCR - Fine-tuned",
                    lines=1,
                    max_lines=1,
                    interactive=False,
                    container=False,
                    elem_id="titlebar-search",
                    scale=1,
                )
                gr.HTML(
                    "<div aria-hidden=\"true\"></div>",
                    elem_id="titlebar-balance",
                    scale=0,
                    min_width=210,
                )

            with gr.Column(elem_id="workspace"):
                with gr.Column(elem_id="editor"):
                    gr.Markdown("Workspace / Line recognition", elem_id="breadcrumb")
                    gr.Markdown(
                        "# Handwritten line recognition",
                        elem_id="editor-heading",
                    )
                    gr.Markdown(
                        "Add a cropped line image to get a Khmer transcription from the local model.",
                        elem_id="editor-description",
                    )

                    with gr.Row(elem_id="work-panels", equal_height=True):
                        with gr.Column(scale=1, min_width=0, elem_id="source-panel"):
                            gr.Markdown("Source image", elem_classes=["panel-label"])
                            image_input = gr.Image(
                                label="Source image",
                                show_label=False,
                                type="pil",
                                image_mode="RGB",
                                sources=["upload"],
                                buttons=["fullscreen"],
                                height=320,
                                alt_text="Uploaded handwritten line",
                                elem_id="image-upload",
                            )
                        with gr.Column(scale=1, min_width=0, elem_id="result-panel"):
                            gr.Markdown("Transcription", elem_classes=["panel-label"])
                            recognized_text = gr.Textbox(
                                label="Transcription",
                                show_label=False,
                                placeholder="Your transcription will appear here.",
                                lines=8,
                                max_lines=8,
                                interactive=False,
                                container=False,
                                buttons=["copy"],
                                elem_id="recognized",
                            )

                    with gr.Row(elem_id="actions"):
                        run_button = gr.Button(
                            "Recognize",
                            variant="primary",
                            scale=0,
                            min_width=164,
                            elem_id="run-button",
                        )
                        clear_button = gr.Button(
                            "Clear",
                            scale=0,
                            min_width=92,
                            elem_id="clear-button",
                        )

        run_button.click(
            fn=run_recognition,
            inputs=image_input,
            outputs=recognized_text,
            show_progress="minimal",
        )
        clear_button.click(
            fn=reset_workspace,
            inputs=None,
            outputs=[image_input, recognized_text],
            queue=False,
        )

    return app
