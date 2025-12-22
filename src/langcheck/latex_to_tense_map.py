"""Convert LaTeX sources into plain text and run tense analysis."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
from pathlib import Path

import spacy

from langcheck import tense_map


TABULAR_BEGIN_PATTERN = (
    r"\\begin\{tabular\}"
    r"(?:\[[^\]]*\])?"
    r"\s*\{[^}]*\}"
)
TABULAR_END_PATTERN = r"\\end\{tabular\}"
TABULAR_TOKEN_PATTERN = re.compile(
    rf"{TABULAR_BEGIN_PATTERN}|{TABULAR_END_PATTERN}"
)


def strip_tabular_blocks(text: str) -> str:
    """Remove LaTeX tabular environments from a string."""
    stripped_parts: list[str] = []
    depth = 0
    last_pos = 0
    for match in TABULAR_TOKEN_PATTERN.finditer(text):
        token = match.group(0)
        if token.startswith("\\begin{tabular}"):
            if depth == 0:
                stripped_parts.append(text[last_pos : match.start()])
            depth += 1
        else:
            if depth > 0:
                depth -= 1
                if depth == 0:
                    last_pos = match.end()
    if depth == 0:
        stripped_parts.append(text[last_pos:])
    return "".join(stripped_parts)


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


def run_tense_map(
    text_path: Path,
    output_path: Path,
    model: str,
    include_headings: bool,
) -> None:
    """Run tense map analysis on a plain text file."""
    text = text_path.read_text(encoding="utf-8")
    nlp = spacy.load(model)
    sentences = tense_map.iter_sentences(nlp, text)
    docs = list(nlp.pipe(sentences))
    if include_headings:
        tense_labels = [tense_map.sentence_tense(doc) for doc in docs]
    else:
        filtered = [
            (sentence, doc)
            for sentence, doc in zip(sentences, docs, strict=True)
            if not tense_map.is_heading_sentence(doc)
        ]
        sentences = [sentence for sentence, _ in filtered]
        tense_labels = [tense_map.sentence_tense(doc) for _, doc in filtered]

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
        "--expanded-output",
        type=Path,
        help="Optional path to write the latexpand output.",
    )
    parser.add_argument(
        "--stripped-output",
        type=Path,
        help="Optional path to write the tabular-stripped LaTeX output.",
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
    parser.add_argument(
        "--skip-latexpand",
        action="store_true",
        help="Skip latexpand and use the input TeX file as-is.",
    )
    parser.add_argument(
        "--skip-strip-tabular",
        action="store_true",
        help="Skip stripping tabular environments from the LaTeX.",
    )
    parser.add_argument(
        "--skip-pandoc",
        action="store_true",
        help="Skip pandoc conversion and analyze the LaTeX directly.",
    )
    parser.add_argument(
        "--include-headings",
        action="store_true",
        help="Include heading-like lines in the tense analysis.",
    )
    parser.add_argument(
        "--print-expanded",
        action="store_true",
        help="Print the latexpand output to stdout.",
    )
    parser.add_argument(
        "--print-stripped",
        action="store_true",
        help="Print the tabular-stripped LaTeX output to stdout.",
    )
    parser.add_argument(
        "--print-plain",
        action="store_true",
        help="Print the plain text output to stdout.",
    )
    args = parser.parse_args()

    expanded = (
        args.tex_path.read_text(encoding="utf-8")
        if args.skip_latexpand
        else run_latexpand(args.tex_path)
    )
    if args.expanded_output:
        args.expanded_output.parent.mkdir(parents=True, exist_ok=True)
        args.expanded_output.write_text(expanded, encoding="utf-8")
    if args.print_expanded:
        print("--- latexpand output ---")
        print(expanded)

    stripped = expanded if args.skip_strip_tabular else strip_tabular_blocks(expanded)
    if args.stripped_output:
        args.stripped_output.parent.mkdir(parents=True, exist_ok=True)
        args.stripped_output.write_text(stripped, encoding="utf-8")
    if args.print_stripped:
        print("--- stripped LaTeX output ---")
        print(stripped)

    plain_text = stripped if args.skip_pandoc else run_pandoc(stripped)
    if args.print_plain:
        print("--- plain text output ---")
        print(plain_text)

    args.text_output.parent.mkdir(parents=True, exist_ok=True)
    args.text_output.write_text(plain_text, encoding="utf-8")

    run_tense_map(
        args.text_output,
        args.image_output,
        args.model,
        args.include_headings,
    )


if __name__ == "__main__":
    main()
