"""Loading and searching the doctor-reviewed glossary."""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from pathlib import Path

from .text import normalize, strip_accents

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
GLOSSARY_FILE = DATA_DIR / "glossary.txt"

# Aliases that are too generic to be spotted inside free text (they are still
# used when the whole query is exactly that word).
TEXT_SCAN_SKIP = {
    "script", "growth", "mass", "masse", "scope", "radio", "sortie", "outlook",
    "jab", "hypo", "faint", "tension", "saturation", "temperature",
    "swelling", "diagnose", "diagnosed", "reflux", "mitral", "infectious",
    "chronically", "symptoms", "pulse", "heartbeat", "discharged", "secretion",
    "secretions", "in remission", "rx", "bili", "gastro", "physio", "kine",
}


@dataclass
class Entry:
    id: str
    term_en: str
    term_fr: str
    aliases: list[str]
    category: str
    context: set[str]
    definition_en: str
    definition_fr: str

    def term(self, lang: str) -> str:
        return self.term_fr if lang == "fr" else self.term_en

    def definition(self, lang: str) -> str:
        return self.definition_fr if lang == "fr" else self.definition_en

    def other_term(self, lang: str) -> str:
        return self.term_en if lang == "fr" else self.term_fr


@dataclass
class Match:
    """A glossary key found in the user's input."""
    key: str                 # normalized key that matched
    surface: str             # text as written by the user
    entry_ids: list[str]     # one id = clear, several = ambiguous
    start: int = 0           # token position (text mode)
    resolved: str | None = None   # id chosen by context, if any


def _stem(tok: str) -> str:
    return tok[:5] if len(tok) >= 5 else tok


@dataclass
class Glossary:
    entries: dict[str, Entry]
    index: dict[str, set[str]] = field(default_factory=dict)        # key -> ids
    cased: dict[str, set[str]] = field(default_factory=dict)        # short key -> allowed spellings

    @classmethod
    def load(cls, path: Path = GLOSSARY_FILE) -> "Glossary":
        entries: dict[str, Entry] = {}
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) != 8:
                raise ValueError(f"glossary line {lineno}: expected 8 fields, got {len(parts)}")
            eid, en, fr, aliases, cat, ctx, d_en, d_fr = (p.strip() for p in parts)
            if eid in entries:
                raise ValueError(f"glossary line {lineno}: duplicate id {eid}")
            entries[eid] = Entry(
                id=eid, term_en=en, term_fr=fr,
                aliases=[a.strip() for a in aliases.split(";") if a.strip()],
                category=cat, context=set(normalize(ctx).split()),
                definition_en=d_en, definition_fr=d_fr,
            )
        g = cls(entries)
        g._build_index()
        return g

    # ------------------------------------------------------------------ index
    def _add_key(self, surface: str, eid: str) -> None:
        key = normalize(re.sub(r"\(.*?\)", "", surface))   # "Discharge (body fluid)" -> "discharge"
        full = normalize(surface)
        for k in {key, full}:
            if not k:
                continue
            self.index.setdefault(k, set()).add(eid)
            if len(k.replace(" ", "")) <= 3:
                self.cased.setdefault(k, set()).add(surface.strip())

    def _build_index(self) -> None:
        for e in self.entries.values():
            for s in [e.term_en, e.term_fr, *e.aliases]:
                self._add_key(s, e.id)
        self._max_ngram = max(len(k.split()) for k in self.index)
        self._fuzzy_keys = [k for k in self.index if len(k) >= 4]

    # ---------------------------------------------------------------- queries
    def exact(self, phrase: str) -> list[str]:
        return sorted(self.index.get(normalize(phrase), set()))

    def is_ambiguous_key(self, key: str) -> bool:
        return len(self.index.get(key, ())) > 1

    def fuzzy(self, phrase: str, n: int = 3, cutoff: float = 0.78) -> list[tuple[str, float]]:
        """Closest keys to a misspelt query, with their similarity ratio."""
        q = normalize(phrase)
        if len(q) < 4:
            return []
        out = []
        for k in difflib.get_close_matches(q, self._fuzzy_keys, n=n, cutoff=cutoff):
            out.append((k, difflib.SequenceMatcher(None, q, k).ratio()))
        return out

    def scan(self, text: str) -> list[Match]:
        """Find every glossary term inside a free text (longest match first)."""
        raw_tokens = re.findall(r"[A-Za-zÀ-ÿœŒ0-9+]+", text)
        norm = [normalize(t) for t in raw_tokens]
        found: list[Match] = []
        i = 0
        while i < len(norm):
            hit = None
            for n in range(min(self._max_ngram, len(norm) - i), 0, -1):
                key = " ".join(norm[i:i + n])
                if key not in self.index or key in TEXT_SCAN_SKIP:
                    continue
                surface = " ".join(raw_tokens[i:i + n])
                if key in self.cased:
                    # short abbreviations (MS, PE, Ca, K...) must be written as an
                    # abbreviation, so the French "ça" or English "pe" do not match.
                    # (compared WITH accents: "Ça" is not "Ca").
                    if len(key.replace(" ", "")) < 2:
                        continue
                    if not ((surface.isupper() and surface.isascii()) or surface in self.cased[key]):
                        continue
                hit = Match(key=key, surface=surface,
                            entry_ids=sorted(self.index[key]), start=i)
                i += n
                break
            if hit:
                if all(m.key != hit.key for m in found):
                    found.append(hit)
            else:
                i += 1
        return found

    def disambiguate(self, ids: list[str], context_text: str, exclude: str = "") -> str | None:
        """Pick one sense using the words around the term. None if unclear."""
        ctx = {_stem(t) for t in normalize(context_text).split() if len(t) > 2}
        ctx -= {_stem(t) for t in normalize(exclude).split()}
        if not ctx:
            return None
        scores = []
        for eid in ids:
            e = self.entries[eid]
            words = set(e.context) | set(normalize(e.term_en).split()) | set(normalize(e.term_fr).split())
            words -= set(normalize(exclude).split())
            scores.append((len(ctx & {_stem(w) for w in words}), eid))
        scores.sort(reverse=True)
        if scores[0][0] > 0 and (len(scores) == 1 or scores[0][0] > scores[1][0]):
            return scores[0][1]
        return None

    def categories(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for e in self.entries.values():
            out[e.category] = out.get(e.category, 0) + 1
        return out
