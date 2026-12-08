# DSA Final Project — Search Engine with GUI

A simple, zero-dependency Python search engine with a Tkinter GUI, built from scratch for the DSA Final Project.

## Features
- **Inverted Index + TF-IDF Ranking** (`search_engine.py`): Indexes all 30 documents in `dataset/docs/` and ranks single-word and multi-word queries by relevance.
- **Trie (Prefix Tree) Autocomplete** (`search_engine.py`): Live prefix suggestions ranked by corpus word frequency as you type.
- **Levenshtein Edit Distance Autocorrect** (`search_engine.py`): Dynamic programming spellchecker powering the clickable *"Did you mean?"* prompt.
- **Interactive Desktop GUI** (`app.py`): Search bar, live autocomplete dropdown, autocorrect banner, ranked results list, and full document viewer.

## Requirements
- Python 3.10+ (uses only the Python standard library: `tkinter`, `math`, `re`, `pathlib`, `unittest`).

## How to Run

### Launch the GUI
```bash
python app.py
```

### Run Standard Test Cases
```bash
python test_search_engine.py
```

## Project Structure
```text
DSA-Final-Project/
├── app.py                   # Tkinter graphical user interface
├── search_engine.py         # Inverted Index, TF-IDF, Trie, Levenshtein DP
├── test_search_engine.py    # Automated tests for STANDARD_TEST_CASES.md
├── DOCUMENTATION_PAPER.md   # Project documentation paper
├── README.md
└── dataset/
    ├── STANDARD_TEST_CASES.md
    └── docs/                # 30 shared .txt documents (unmodified)
```
