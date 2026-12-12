"""Readability scores (no external dependency).

English: Flesch Reading Ease   = 206.835 - 1.015*ASL - 84.6*ASW
French : Kandel & Moles (1958) = 207     - 1.015*ASL - 73.6*ASW
ASL = average sentence length (words), ASW = average syllables per word.
Higher = easier. 60+ is "plain language" for the general public.
"""
from __future__ import annotations

import re

from .text import strip_accents

_VOWELS_EN = "aeiouy"
_VOWELS_FR = "aeiouy"


def _syllables_en(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def _syllables_fr(word: str) -> int:
    w = word.lower()
    w = re.sub(r"([éèêë])(?=[aeiouyàâîôûé])", r"\1-", w)   # "créa" = cré-a (2 syllables)
    w = re.sub(r"(?<=[aeiouy])([ïü])", r"-\1", w)          # "naïf" = na-ïf
    w = re.sub(r"[^a-z-]", "", strip_accents(w)).replace("-", "q")
    if not w:
        return 0
    w = re.sub(r"(es|e|ent)$", "", w) if len(w) > 3 else w      # mute endings
    n = len(re.findall(r"[aeiouy]+", w))
    return max(1, n)


def _split(text: str) -> tuple[list[str], list[str]]:
    sentences = [s for s in re.split(r"[.!?;:]+", text) if s.strip()]
    words = re.findall(r"[A-Za-zÀ-ÿœŒ']+", text)
    return sentences, words


def score(text: str, lang: str = "en") -> float:
    sentences, words = _split(text)
    if not words:
        return 0.0
    count = _syllables_fr if lang == "fr" else _syllables_en
    asl = len(words) / max(1, len(sentences))
    asw = sum(count(w) for w in words) / len(words)
    if lang == "fr":
        value = 207 - 1.015 * asl - 73.6 * asw
    else:
        value = 206.835 - 1.015 * asl - 84.6 * asw
    return round(min(100.0, max(0.0, value)), 1)   # reported on the usual 0-100 scale


def label(value: float, lang: str = "en") -> str:
    if value >= 70:
        return "très facile" if lang == "fr" else "very easy"
    if value >= 60:
        return "facile" if lang == "fr" else "easy"
    if value >= 50:
        return "assez difficile" if lang == "fr" else "fairly difficult"
    return "difficile" if lang == "fr" else "difficult"
