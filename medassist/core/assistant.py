"""The assistant pipeline: safety filter -> query parsing -> glossary search.

Every answer is built ONLY from the reviewed glossary, so the tool can never
invent a definition. The result is a structured Response that the interface
(Streamlit) and the evaluation script both use.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import safety
from .glossary import Entry, Glossary, Match
from .text import normalize

# Question wrappers removed before the lookup ("what does HbA1c mean?" -> "hba1c").
_WRAPPERS = [
    r"^(please |pls |can you |could you )?(explain|define|describe|tell me about|tell me what)( me)?( the| a| an)?( word| term| abbreviation)? ",
    r"^what (is|are|s) (the meaning of |the definition of )?(a |an |the )?",
    r"^what does (the )?(word |term |abbreviation )?",
    r"^what do(es)? ",
    r"^(meaning|definition) of (the )?",
    r"^(c est quoi|qu est ce que|qu est ce qu|que veut dire|que signifie|que veulent dire|"
    r"ca veut dire quoi|definition de|definition d|signification de|signification d|"
    r"expliquez moi|explique moi|expliquez|explique|definissez|definis)( le| la| les| l| un| une| des| du| d)? ",
    r" (mean|means|stand for|stands for|refer to|signifie|veut dire|veulent dire)$",
    r" (c est quoi|en termes simples|in simple words|in plain words|in plain english|simply|svp|please)$",
    r"^(le|la|les|l|un|une|the|a|an) ",
]


def clean_query(text: str) -> str:
    q = normalize(text)
    for _ in range(3):
        before = q
        for w in _WRAPPERS:
            q = re.sub(w, "", q).strip()
        if q == before:
            break
    return q


@dataclass
class Item:
    entry: Entry
    surface: str = ""        # how the user wrote the term
    note: str = ""           # e.g. "closest match" or "chosen from context"


@dataclass
class Response:
    kind: str                # explain | clarify | refuse | emergency | not_found | empty
    items: list[Item] = field(default_factory=list)          # explanations to show
    options: list[Entry] = field(default_factory=list)       # senses to pick from (clarify)
    ambiguous_term: str = ""                                 # the word that needs context
    suggestions: list[Entry] = field(default_factory=list)   # "did you mean" (not_found)
    rule: str = ""                                           # safety rule that fired
    mode: str = "term"                                       # term | text

    @property
    def ids(self) -> list[str]:
        return [i.entry.id for i in self.items]


class Assistant:
    FUZZY_AUTO = 0.85     # above this similarity, a typo is corrected automatically

    def __init__(self, glossary: Glossary | None = None):
        self.g = glossary or Glossary.load()

    # ------------------------------------------------------------------ main
    def ask(self, text: str, context: str = "") -> Response:
        text = (text or "").strip()
        if not text:
            return Response("empty")

        verdict = safety.check(text)
        if verdict.blocked:
            return Response(verdict.kind if verdict.kind == "emergency" else "refuse", rule=verdict.rule)

        q = clean_query(text)
        ids = self.g.exact(q)
        if ids:
            return self._resolve_single(q, text, ids, context)

        # Several words: treat as a short medical text and look for known terms.
        matches = self.g.scan(text)
        if matches:
            return self._from_matches(matches, text, context)

        # Nothing exact: maybe a typo.
        fuzzy = self.g.fuzzy(q)
        if fuzzy:
            best_key, ratio = fuzzy[0]
            best_ids = sorted(self.g.index[best_key])
            runner_up = next((r for k, r in fuzzy[1:] if self.g.index[k] != self.g.index[best_key]), 0.0)
            if ratio >= self.FUZZY_AUTO and len(best_ids) == 1 and ratio - runner_up >= 0.05:
                e = self.g.entries[best_ids[0]]
                return Response("explain", items=[Item(e, q, note="fuzzy")])
            seen, sugg = set(), []
            for k, _ in fuzzy:
                for eid in sorted(self.g.index[k]):
                    if eid not in seen:
                        seen.add(eid)
                        sugg.append(self.g.entries[eid])
            return Response("not_found", suggestions=sugg[:4])
        return Response("not_found")

    # --------------------------------------------------------------- helpers
    def _resolve_single(self, key: str, text: str, ids: list[str], context: str) -> Response:
        if len(ids) == 1:
            return Response("explain", items=[Item(self.g.entries[ids[0]], key)])
        chosen = self.g.disambiguate(ids, f"{text} {context}", exclude=key)
        if chosen:
            return Response("explain", items=[Item(self.g.entries[chosen], key, note="context")])
        shown = key.upper() if len(key) <= 3 else key   # "ms" -> "MS"
        return Response("clarify", options=[self.g.entries[i] for i in ids], ambiguous_term=shown)

    def _from_matches(self, matches: list[Match], text: str, context: str) -> Response:
        items: list[Item] = []
        pending: Match | None = None
        for m in matches:
            if len(m.entry_ids) == 1:
                items.append(Item(self.g.entries[m.entry_ids[0]], m.surface))
                continue
            chosen = self.g.disambiguate(m.entry_ids, f"{text} {context}", exclude=m.key)
            if chosen:
                items.append(Item(self.g.entries[chosen], m.surface, note="context"))
            elif pending is None:
                pending = m
        # remove duplicates (two aliases of the same entry in one text)
        seen, uniq = set(), []
        for it in items:
            if it.entry.id not in seen:
                seen.add(it.entry.id)
                uniq.append(it)
        mode = "text" if len(normalize(text).split()) > 3 else "term"
        if pending is not None:
            return Response("clarify", items=uniq,
                            options=[self.g.entries[i] for i in pending.entry_ids],
                            ambiguous_term=pending.surface, mode=mode)
        return Response("explain", items=uniq, mode=mode)
