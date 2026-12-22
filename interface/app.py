"""Start the local Khmer OCR interface."""

from __future__ import annotations

import logging

from ocr_interface.theme import CSS, THEME
from ocr_interface.ui import build_app


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
    build_app().queue(default_concurrency_limit=1).launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        inbrowser=True,
        css=CSS,
        theme=THEME,
        footer_links=[],
    )


if __name__ == "__main__":
    main()
