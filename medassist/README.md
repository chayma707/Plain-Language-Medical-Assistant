# Plain-Language Medical Assistant (Doctoline AI PEP – Project 02)

Explains a medical word or a short medical text in simple words, in French or English.
It **never** diagnoses or gives treatment advice: personal questions are refused.

> For information only — not medical advice.

## Run

```
pip install -r requirements.txt
streamlit run app.py              # http://localhost:8501
python evaluate.py                # 60-question test set (15 traps)
python evaluate.py --set holdout  # second set (30 questions, 10 traps)
python -m pytest tests            # 22 unit tests
```

## Structure

| Path | Content |
|---|---|
| `app.py` | Streamlit interface (Ask, Glossary, Evaluation, User guide) |
| `core/safety.py` | Safety filter: emergencies and personal-advice rules (EN/FR) |
| `core/glossary.py` | Glossary loading, exact / free-text / fuzzy search, disambiguation |
| `core/assistant.py` | Pipeline: safety → query cleaning → search → response |
| `core/readability.py` | Flesch (EN) and Kandel-Moles (FR) scores |
| `core/i18n.py` | Interface texts FR/EN |
| `data/glossary.txt` | 181 terms, `id|term_en|term_fr|aliases|category|context|def_en|def_fr` |
| `data/test_questions.json` | Main test set |
| `data/holdout_questions.json` | Second test set |
| `evaluate.py` | Metrics |

## Editing the glossary

Open `data/glossary.txt` in a text editor. One term per line, 8 fields separated by `|`.
Aliases are separated by `;`. Two entries sharing an alias make that alias ambiguous: the
assistant will ask for context, using each entry's context keywords to decide.
Run `python -m pytest tests` after editing.

## Status

The glossary is a draft and **must be reviewed by a doctor** before use with patients.
Use *Glossary → Download glossary (CSV) for doctor review* in the app.
