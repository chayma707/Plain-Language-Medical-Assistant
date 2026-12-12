"""Text normalisation helpers shared by the search and the safety filter."""
import re
import unicodedata


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def normalize(s: str) -> str:
    """Lower-case, remove accents, turn punctuation into spaces, collapse spaces.

    Hyphens and apostrophes become spaces so "D-dimer" == "d dimer" and
    "Alzheimer's" == "alzheimer s".
    """
    s = strip_accents(s).lower()
    s = s.replace("œ", "oe").replace("æ", "ae")
    s = re.sub(r"[^a-z0-9+]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def tokens(s: str) -> list[str]:
    return normalize(s).split()
