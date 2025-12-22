"""Convert LaTeX sources into plain text and run tense analysis."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
from pathlib import Path

import spacy

from langcheck import tense_map


TABULAR_PATTERN = r"\\begin\{tabular\}.*?\\end\{tabular\}"


def strip_tabular_blocks(text: str) -> str:
    """Remove LaTeX tabular environments from a string."""
    return re.sub(TABULAR_PATTERN, "", text, flags=re.DOTALL)


def run_latexpand(path: Path) -> str:
    """Expand LaTeX source files using latexpand."""
    original_cwd = Path.cwd()
    os.chdir(path.parent)
    try:
        result = subprocess.run(
            ["latexpand", path.name],
            check=True,
            capture_output=True,
            text=True,
        )
    finally:
        os.chdir(original_cwd)
    return result.stdout


def run_pandoc(text: str) -> str:
    """Convert LaTeX text to plain text using pandoc."""
    result = subprocess.run(
        ["pandoc", "-f", "latex", "-t", "plain"],
        input=text,
        text=True,
        check=True,
        capture_output=True,
    )
    return result.stdout


def run_tense_map(text_path: Path, output_path: Path, model: str) -> None:
    """Run tense map analysis on a plain text file."""
    text = text_path.read_text(encoding="utf-8")
    nlp = spacy.load(model)
    sentences = tense_map.iter_sentences(nlp, text)
    tense_labels = tense_map.analyze_document(nlp, sentences)

    for sentence, label in zip(sentences, tense_labels, strict=True):
        print(f"{label}: {sentence}")

    tense_map.plot_tense_map(tense_labels, output_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert LaTeX to plain text and run tense map analysis."
    )
    parser.add_argument("tex_path", type=Path, help="Path to the LaTeX source file.")
    parser.add_argument(
        "--text-output",
        type=Path,
        default=Path("expanded.txt"),
        help="Path to write the plain text output.",
    )
    parser.add_argument(
        "--image-output",
        type=Path,
        default=Path("tense_map.png"),
        help="Path to write the tense map image.",
    )
    parser.add_argument(
        "--model",
        default="en_core_web_sm",
        help="spaCy model to load (default: en_core_web_sm).",
    )
    args = parser.parse_args()

    expanded = run_latexpand(args.tex_path)
    stripped = strip_tabular_blocks(expanded)
    plain_text = run_pandoc(stripped)

    args.text_output.parent.mkdir(parents=True, exist_ok=True)
    args.text_output.write_text(plain_text, encoding="utf-8")

    run_tense_map(args.text_output, args.image_output, args.model)


if __name__ == "__main__":
    main()
