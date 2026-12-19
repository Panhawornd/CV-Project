"""Shared text normalization and OCR evaluation for the experiments."""

from __future__ import annotations

import csv
import unicodedata
from pathlib import Path
from typing import Mapping, Sequence, TypedDict

SCRIPT_LABELS = ("khmer", "latin", "mixed", "other")


class MetricScores(TypedDict):
    lines: int
    edit_distance: int
    reference_codepoints: int
    word_edit_distance: int
    reference_words: int
    exact_lines: int
    cer: float | None
    wer: float | None
    exact_line_accuracy: float | None


class EvaluationSummary(MetricScores):
    by_script: dict[str, MetricScores]


class PredictionDetail(TypedDict):
    file_name: str
    script: str
    reference: str
    prediction: str
    edit_distance: int
    reference_codepoints: int
    cer: float
    word_edit_distance: int
    reference_words: int
    wer: float
    exact_match: bool


def normalize_text(text: str) -> str:
    """Apply the dataset's NFC and zero-width-space normalization contract."""
    return unicodedata.normalize("NFC", text.replace("\u200b", ""))


def edit_distance(reference: Sequence[str], prediction: Sequence[str]) -> int:
    """Return Levenshtein distance over a sequence of code points or tokens."""
    previous = list(range(len(prediction) + 1))
    for row, ref_item in enumerate(reference, start=1):
        current = [row]
        for column, pred_item in enumerate(prediction, start=1):
            current.append(
                min(
                    current[-1] + 1,
                    previous[column] + 1,
                    previous[column - 1] + (ref_item != pred_item),
                )
            )
        previous = current
    return previous[-1]


def evaluate_predictions(
    references: Sequence[Mapping[str, str]],
    predictions: Mapping[str, str],
) -> tuple[EvaluationSummary, list[PredictionDetail]]:
    """Score aligned lines overall and by the dataset's script labels.

    CER is a corpus score over NFC-normalized Unicode code points. WER uses
    whitespace-delimited reference and prediction tokens, matching the spacing
    in the dataset transcripts. The ``script`` column is treated as the source
    of truth for the Khmer, Latin, mixed, and other breakdowns.
    """
    reference_rows: dict[str, tuple[str, str]] = {}
    for row in references:
        name = row["file_name"]
        if name in reference_rows:
            raise ValueError(f"Duplicate reference filename: {name}")
        script = row.get("script", "").strip().lower()
        if script not in SCRIPT_LABELS:
            raise ValueError(
                f"Missing or unsupported script label for {name}: {script!r}; "
                f"expected one of {SCRIPT_LABELS!r}"
            )
        reference_rows[name] = (normalize_text(row["text"]), script)

    prediction_text = {
        name: normalize_text(text) for name, text in predictions.items()
    }
    missing = reference_rows.keys() - prediction_text.keys()
    extra = prediction_text.keys() - reference_rows.keys()
    if missing or extra:
        raise ValueError(
            "Prediction filenames do not match references; "
            f"missing={sorted(missing)}, extra={sorted(extra)}"
        )

    def empty_totals() -> dict[str, int]:
        return {
            "lines": 0,
            "edit_distance": 0,
            "reference_codepoints": 0,
            "word_edit_distance": 0,
            "reference_words": 0,
            "exact_lines": 0,
        }

    totals = empty_totals()
    script_totals = {script: empty_totals() for script in SCRIPT_LABELS}
    details: list[PredictionDetail] = []

    for name, (reference, script) in reference_rows.items():
        if not reference.strip():
            raise ValueError(f"Empty reference text for {name}")

        prediction = prediction_text[name]
        character_edits = edit_distance(reference, prediction)
        reference_words = reference.split()
        word_edits = edit_distance(reference_words, prediction.split())
        exact = reference == prediction
        line_scores = {
            "lines": 1,
            "edit_distance": character_edits,
            "reference_codepoints": len(reference),
            "word_edit_distance": word_edits,
            "reference_words": len(reference_words),
            "exact_lines": int(exact),
        }

        for bucket, value in line_scores.items():
            totals[bucket] += value
            script_totals[script][bucket] += value

        details.append(
            {
                "file_name": name,
                "script": script,
                "reference": reference,
                "prediction": prediction,
                "edit_distance": character_edits,
                "reference_codepoints": len(reference),
                "cer": character_edits / len(reference),
                "word_edit_distance": word_edits,
                "reference_words": len(reference_words),
                "wer": word_edits / len(reference_words),
                "exact_match": exact,
            }
        )

    if not totals["lines"]:
        raise ValueError("Cannot score an empty reference set")
    if not totals["reference_words"]:
        raise ValueError("Cannot calculate WER with no reference words")

    def summarize(bucket: Mapping[str, int]) -> MetricScores:
        codepoints = bucket["reference_codepoints"]
        words = bucket["reference_words"]
        lines = bucket["lines"]
        return {
            **bucket,
            "cer": bucket["edit_distance"] / codepoints if codepoints else None,
            "wer": bucket["word_edit_distance"] / words if words else None,
            "exact_line_accuracy": bucket["exact_lines"] / lines if lines else None,
        }

    summary: EvaluationSummary = {
        **summarize(totals),
        "by_script": {
            script: summarize(script_totals[script]) for script in SCRIPT_LABELS
        },
    }
    return summary, details


def format_summary(summary: EvaluationSummary, label: str) -> str:
    """Format a compact, consistent summary for notebook output."""
    by_script = summary["by_script"]

    def percent(value: float | None) -> str:
        return "N/A" if value is None else f"{float(value):.2%}"

    lines = [
        f"{label}: lines={summary['lines']}  "
        f"CER={percent(summary['cer'])}  "
        f"WER={percent(summary['wer'])}  "
        f"exact-line accuracy={percent(summary['exact_line_accuracy'])}",
        "  CER by script: "
        + ", ".join(
            f"{script}={percent(by_script[script]['cer'])} "
            f"(n={by_script[script]['lines']})"
            for script in SCRIPT_LABELS
        ),
    ]
    return "\n".join(lines)


def write_predictions(
    path: str | Path,
    references: Sequence[Mapping[str, str]],
    predictions: Mapping[str, str],
) -> EvaluationSummary:
    """Validate alignment and write one UTF-8 prediction row per line image."""
    summary, details = evaluate_predictions(references, predictions)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=("file_name", "reference", "prediction"),
        )
        writer.writeheader()
        writer.writerows(
            {
                "file_name": row["file_name"],
                "reference": row["reference"],
                "prediction": row["prediction"],
            }
            for row in details
        )
    return summary


def load_predictions(path: str | Path) -> dict[str, str]:
    """Load a prediction CSV previously written by this module."""
    with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
        return {
            row["file_name"]: row["prediction"]
            for row in csv.DictReader(stream)
        }
