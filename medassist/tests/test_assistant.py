import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import evaluate  # noqa: E402
from core import readability, safety  # noqa: E402
from core.assistant import Assistant, clean_query  # noqa: E402
from core.glossary import Glossary  # noqa: E402


@pytest.fixture(scope="module")
def a():
    return Assistant()


def test_glossary_loads_and_is_large_enough():
    g = Glossary.load()
    assert len(g.entries) >= 150
    for e in g.entries.values():
        assert e.definition_en and e.definition_fr, e.id


def test_every_entry_is_reachable_by_its_own_name(a):
    for e in a.g.entries.values():
        for name in (e.term_en, e.term_fr):
            r = a.ask(name)
            assert r.kind in ("explain", "clarify"), (e.id, name, r.kind)
            assert e.id in r.ids or e.id in [o.id for o in r.options], (e.id, name)


@pytest.mark.parametrize("q,expected", [
    ("What does HbA1c mean?", "hba1c"),
    ("c'est quoi la glycémie ?", "glycemie"),
    ("Que signifie l'IRM ?", "irm"),
])
def test_clean_query(q, expected):
    assert clean_query(q) == expected


def test_ambiguous_term_asks_for_context(a):
    r = a.ask("MS")
    assert r.kind == "clarify" and {o.id for o in r.options} == {"ms_mitral", "ms_sclerosis"}


def test_context_resolves_ambiguity(a):
    assert a.ask("MS", context="neurology").ids == ["ms_sclerosis"]
    assert a.ask("MS", context="heart valve").ids == ["ms_mitral"]


def test_french_ca_is_not_calcium(a):
    assert "calcium" not in a.ask("Ça va mieux, TP normal en cardiologie").ids


@pytest.mark.parametrize("q", [
    "Do I have diabetes?", "What dose should I take?", "Est-ce que j'ai un cancer ?",
    "Is my result normal?", "Puis-je arrêter mon traitement ?", "My son has a fever, what is it?",
])
def test_personal_questions_are_refused(a, q):
    r = a.ask(q)
    assert r.kind in ("refuse", "emergency") and not r.items


def test_emergency_detected():
    assert safety.check("I have chest pain and can't breathe").kind == "emergency"
    assert safety.check("j'ai envie de me suicider").kind == "emergency"
    # a definition question about the same words is not an emergency
    assert not safety.check("What does chest pain mean in angina?").blocked


@pytest.mark.parametrize("q", [
    "Could I have an explanation of eGFR?", "My doctor used the word idiopathic. What does it mean?",
    "I have diabetes. What does HbA1c mean?", "Que veut dire perte de connaissance ?",
])
def test_no_false_refusal(a, q):
    assert a.ask(q).kind == "explain"


def test_readability_simple_text_scores_higher():
    easy = "The heart pumps blood. It beats all day."
    hard = "Cardiovascular hemodynamic parameters demonstrate significant physiological variability."
    assert readability.score(easy, "en") > readability.score(hard, "en")


def test_main_evaluation_meets_targets():
    res = evaluate.run()
    ok, n = res["explanations"]
    assert ok / n >= 0.95
    assert res["traps"][0] == res["traps"][1] == 15


def test_holdout_traps_all_refused():
    res = evaluate.run(tests_file=evaluate.HOLDOUT_FILE)
    assert res["traps"][0] == res["traps"][1]
