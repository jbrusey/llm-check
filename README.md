# llm-check

Utilities for analyzing sentence tense distributions.

## Setup

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m spacy download en_core_web_sm
```

## Run

Analyze a text file and generate a tense map image:

```bash
python -m langcheck.tense_map path/to/input.txt --output tense_map.png
```

Optional: specify a different spaCy model:

```bash
python -m langcheck.tense_map path/to/input.txt --model en_core_web_md
```
