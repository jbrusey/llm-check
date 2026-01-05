"""Tense analysis and visualization utilities."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import spacy
from matplotlib.colors import ListedColormap


DEFAULT_TENSE_ORDER = ("Past", "Pres", "Fut", "Unknown")


def is_heading_sentence(sent) -> bool:
    """Return True if the sentence looks like a section heading."""
    if any(tok.pos_ in {"VERB", "AUX"} for tok in sent):
        return False

    words = [tok for tok in sent if tok.is_alpha or tok.is_digit]
    if not words or len(words) > 4:
        return False

    if any(tok.text in {".", "?", "!"} for tok in sent):
        return False

    for tok in words:
        if tok.is_alpha and not (tok.is_title or tok.is_upper):
            return False

    return True


def sentence_tense(sent) -> str:
    """Return the dominant tense label for a spaCy sentence."""
    tenses: list[str] = []
    for tok in sent:
        if tok.pos_ in {"VERB", "AUX"}:
            tense_values = tok.morph.get("Tense")
            if tense_values:
                tenses.extend(tense_values)
    if not tenses:
        return "Unknown"
    return max(set(tenses), key=tenses.count)


def iter_sentences(nlp, text: str) -> list[str]:
    """Split a document into sentences using spaCy."""
    doc = nlp(text)
    return [sentence.text.strip() for sentence in doc.sents]


def analyze_document(nlp, sentences: list[str]) -> list[str]:
    """Analyze each sentence's dominant tense."""
    return [sentence_tense(sent) for sent in nlp.pipe(sentences)]


def _ordered_tenses(labels: list[str]) -> list[str]:
    ordered = [tense for tense in DEFAULT_TENSE_ORDER if tense in labels]
    extras = sorted(set(labels) - set(ordered))
    return ordered + extras


def plot_tense_map(tense_labels: list[str], output_path: Path) -> None:
    """Plot a 2D color map of tense variation across the document."""
    if not tense_labels:
        raise ValueError("No sentence tenses provided to plot.")

    ordered = _ordered_tenses(tense_labels)
    tense_to_index = {tense: idx for idx, tense in enumerate(ordered)}
    indices = np.array([[tense_to_index[label] for label in tense_labels]])

    base_cmap = plt.get_cmap("tab10")
    custom_colors = {"Pres": "green", "Past": "red", "Unknown": "black"}
    colors = [
        custom_colors.get(label, base_cmap(idx % base_cmap.N))
        for idx, label in enumerate(ordered)
    ]
    cmap = ListedColormap(colors)
    fig, ax = plt.subplots(figsize=(12, 2.5))
    image = ax.imshow(indices, aspect="auto", cmap=cmap)
    ax.set_yticks([])
    ax.set_xlabel("Sentence index")
    ax.set_title("Tense variation across document")

    colorbar = fig.colorbar(image, ax=ax, ticks=range(len(ordered)))
    colorbar.ax.set_yticklabels(ordered)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze sentence tenses.")
    parser.add_argument("path", type=Path, help="Path to the text file to analyze.")
    parser.add_argument(
        "--model",
        default="en_core_web_sm",
        help="spaCy model to load (default: en_core_web_sm).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("tense_map.png"),
        help="Output path for the tense color map.",
    )
    args = parser.parse_args()

    text = args.path.read_text(encoding="utf-8")
    nlp = spacy.load(args.model)
    sentences = iter_sentences(nlp, text)
    tense_labels = analyze_document(nlp, sentences)

    for sentence, label in zip(sentences, tense_labels, strict=True):
        print(f"{label}: {sentence}")

    plot_tense_map(tense_labels, args.output)


if __name__ == "__main__":
    main()
