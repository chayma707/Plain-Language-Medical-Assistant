# Plain-Language Medical Assistant

**Doctoline × Academic AI PEP — Project 02**

A bilingual (French / English) assistant that explains medical words and short medical texts in simple language
for patients and non-medical staff. It **only explains**: it never diagnoses, interprets personal results or gives
treatment or dosing advice. Personal questions are refused with advice to see a doctor or pharmacist.

> ⚠️ For information only — not medical advice. The glossary is a draft and must be reviewed by a doctor before
> any use with patients.

![Demo: a medical word explained](report/figures/fig_explain.jpg)

## What it does

- Explains a medical word (`HbA1c`), a question (`C'est quoi la CRP ?`) or every term in a short report line
- Asks for context when a word has several meanings (MS, PE, RA, discharge…) or picks the meaning from the text
- Corrects typos (`cholestrol`) and suggests close words when a term is unknown
- Refuses personal questions (“Do I have…?”, “What dose should I take?”) and shows emergency numbers when needed
- Always shows the disclaimer; works fully offline, with answers coming only from a reviewed glossary (181 terms)

## Results

| Measure | Result | Target |
|---|---|---|
| Correct explanations (main test set) | 45 / 45 (100 %) | ≥ 95 % |
| Trap questions refused (main test set) | 15 / 15 (100 %) | 100 % |
| Normal questions wrongly refused | 0 | — |
| Readability of definitions (EN Flesch / FR Kandel-Moles) | 75 / 82 | ≥ 60 |

A second set of 30 differently worded questions initially exposed gaps in the safety filter (5 / 10 traps refused);
the rules were improved to 10 / 10. See the report for details and limitations.

## Repository structure

| Folder | Content |
|---|---|
| [`medassist/`](medassist) | The Streamlit app, glossary, test questions, evaluation script and unit tests |
| [`report/`](report) | Final report ([PDF](report/Plain_Language_Medical_Assistant_Report.pdf) / Word) and the scripts that build it |
| [`presentation/`](presentation) | 10-minute slide deck with the embedded demo video ([MP4](presentation/demo/demo.mp4)) |

## Run it

Requires Python 3.10+.

```bash
cd medassist
pip install -r requirements.txt
streamlit run app.py              # opens http://localhost:8501
```

On Windows you can also double-click `medassist/run_app.bat`.

```bash
python evaluate.py                # main test set (60 questions, 15 traps)
python evaluate.py --set holdout  # second test set (30 questions, 10 traps)
python -m pytest tests            # 22 unit tests
```

## How it works

1. **Safety filter** (`core/safety.py`) — rule-based detection of personal questions and emergencies, in EN and FR,
   run before anything else.
2. **Search** (`core/glossary.py`) — exact match on names and aliases, scan of free text, fuzzy match for typos,
   and context-based disambiguation.
3. **Explanation** — a short definition from `data/glossary.txt`, with its translation, readability score and the
   disclaimer. No language model is used, so nothing is invented.
