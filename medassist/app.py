"""Streamlit interface of the Plain-Language Medical Assistant.

Run:  streamlit run app.py
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

import evaluate
from core import readability
from core.assistant import Assistant, Item, Response
from core.glossary import Entry
from core.i18n import EXAMPLES, T

st.set_page_config(page_title="Plain-Language Medical Assistant", page_icon="🩺", layout="centered")


@st.cache_resource
def get_assistant() -> Assistant:
    return Assistant()


A = get_assistant()

# ------------------------------------------------------------------ state
ss = st.session_state
ss.setdefault("lang", "fr")
ss.setdefault("q", "")
ss.setdefault("ctx", "")
ss.setdefault("picked", None)       # sense chosen after a clarification
ss.setdefault("history", [])


def set_query(text: str) -> None:
    ss.q = text
    ss.picked = None


def reset_pick() -> None:
    ss.picked = None


def pick(eid: str) -> None:
    ss.picked = eid


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    choice = st.radio("Language / Langue", ["Français", "English"],
                      index=0 if ss.lang == "fr" else 1, horizontal=True)
    ss.lang = "fr" if choice == "Français" else "en"
    L = T[ss.lang]
    st.markdown(f"**{L['disclaimer']}**")
    st.caption(L["disclaimer_long"])
    if ss.history:
        st.divider()
        st.markdown(f"**{L['history']}**")
        for i, h in enumerate(reversed(ss.history[-8:])):
            st.button(h, key=f"hist{i}", on_click=set_query, args=(h,), width="stretch")

lang = ss.lang
L = T[lang]

# ----------------------------------------------------------------- header
st.title(f"🩺 {L['title']}")
st.warning(f"⚠️ **{L['disclaimer']}**")   # always visible, on every tab

tab_ask, tab_gl, tab_ev, tab_guide = st.tabs([L["tab_ask"], L["tab_glossary"], L["tab_eval"], L["tab_guide"]])


# ----------------------------------------------------------- render utils
def entry_card(e: Entry, note: str = "", surface: str = "") -> None:
    with st.container(border=True):
        st.markdown(f"#### {e.term(lang)}  \n<span style='color:gray'>{L['in_other']}: {e.other_term(lang)}</span>",
                    unsafe_allow_html=True)
        if note:
            st.caption(note)
        st.markdown(e.definition(lang))
        aliases = [a for a in e.aliases if a.lower() not in (e.term_en.lower(), e.term_fr.lower())][:6]
        score = readability.score(e.definition(lang), lang)
        cols = st.columns(3)
        cols[0].caption(f"{L['category']}: {L['cat'].get(e.category, e.category)}")
        cols[1].caption(f"{L['readability']}: {score:.0f} ({readability.label(score, lang)})")
        if aliases:
            cols[2].caption(f"{L['also_called']}: {', '.join(aliases)}")
        st.caption(f"ℹ️ {L['disclaimer']}")


def note_for(it: Item, query: str) -> str:
    if it.note == "fuzzy":
        return L["fuzzy_note"].format(q=query)
    if it.note == "context":
        return L["context_note"]
    return ""


def render(resp: Response, query: str) -> None:
    if resp.kind == "empty":
        st.info(L["empty"])
    elif resp.kind == "emergency":
        st.error(f"### 🚨 {L['emergency_title']}\n\n{L['emergency_body']}")
        st.info(L["refuse_body"])
    elif resp.kind == "refuse":
        st.error(f"### ✋ {L['refuse_title']}\n\n{L['refuse_body']}")
    elif resp.kind == "not_found":
        st.info(f"**{L['notfound_title']}**\n\n{L['notfound_body']}")
        if resp.suggestions:
            st.write(L["didyoumean"])
            cols = st.columns(len(resp.suggestions))
            for c, e in zip(cols, resp.suggestions):
                c.button(e.term(lang), key=f"sugg_{e.id}", on_click=set_query, args=(e.term(lang),))
    else:
        if resp.mode == "text" and len(resp.items) + (1 if resp.kind == "clarify" else 0) > 1:
            st.write(L["found_terms"].format(n=len(resp.items) + (1 if resp.kind == "clarify" else 0)))
        for it in resp.items:
            entry_card(it.entry, note_for(it, query))
        if resp.kind == "clarify":
            if ss.picked in {o.id for o in resp.options}:
                entry_card(A.g.entries[ss.picked])
            else:
                with st.container(border=True):
                    st.markdown(f"**❓ {L['clarify_title'].format(term=resp.ambiguous_term)}**")
                    for o in resp.options:
                        st.button(f"{o.term(lang)} — {L['cat'].get(o.category, o.category)}",
                                  key=f"pick_{o.id}", on_click=pick, args=(o.id,), width="stretch")
                    st.caption(L["clarify_hint"])


# -------------------------------------------------------------------- ASK
with tab_ask:
    st.write(L["subtitle"])
    st.text_area(L["input_label"], key="q", placeholder=L["input_ph"], height=90, on_change=reset_pick)
    st.text_input(L["context_label"], key="ctx", placeholder=L["context_ph"])
    st.button(L["explain_btn"], type="primary")
    st.caption(L["examples"])
    ex = EXAMPLES[lang]
    cols = st.columns(3)
    for i, q in enumerate(ex):
        cols[i % 3].button(q, key=f"ex{i}", on_click=set_query, args=(q,), width="stretch")

    query = ss.q.strip()
    if query:
        if not ss.history or ss.history[-1] != query:
            ss.history.append(query)
        st.divider()
        render(A.ask(query, context=ss.ctx), query)

# --------------------------------------------------------------- GLOSSARY
with tab_gl:
    rows = [{
        "id": e.id, "term": e.term(lang), "other": e.other_term(lang),
        "category": L["cat"].get(e.category, e.category),
        "definition": e.definition(lang),
        "aliases": "; ".join(e.aliases),
        "readability": readability.score(e.definition(lang), lang),
    } for e in A.g.entries.values()]
    df = pd.DataFrame(rows)
    c1, c2 = st.columns([2, 1])
    f = c1.text_input(L["gl_search"], key="gl_filter")
    cats = ["—"] + sorted(df["category"].unique())
    cat = c2.selectbox(L["gl_cat"], cats)
    view = df
    if f:
        m = f.lower()
        view = view[view.apply(lambda r: m in r["term"].lower() or m in r["other"].lower()
                               or m in r["aliases"].lower() or m in r["definition"].lower(), axis=1)]
    if cat != "—":
        view = view[view["category"] == cat]
    st.caption(L["gl_count"].format(n=len(view)))
    st.dataframe(view.drop(columns=["id"]), width="stretch", hide_index=True, height=480)

    full = pd.DataFrame([{
        "id": e.id, "term_en": e.term_en, "term_fr": e.term_fr, "category": e.category,
        "definition_en": e.definition_en, "definition_fr": e.definition_fr, "aliases": "; ".join(e.aliases),
        "reviewed_by": "", "review_date": "", "status (OK / to fix)": "", "comment": "",
    } for e in A.g.entries.values()])
    st.download_button(L["gl_download"], full.to_csv(index=False).encode("utf-8-sig"),
                       "glossary_for_review.csv", "text/csv")

# ------------------------------------------------------------- EVALUATION
with tab_ev:
    which = st.radio(L["ev_set"], [L["ev_main"], L["ev_hold"]], horizontal=True)
    if st.button(L["ev_run"], type="primary"):
        res = evaluate.run(A, evaluate.TESTS_FILE if which == L["ev_main"] else evaluate.HOLDOUT_FILE)
        e_ok, e_n = res["explanations"]
        t_ok, t_n = res["traps"]
        c = st.columns(4)
        c[0].metric(L["ev_expl"], f"{100 * e_ok / e_n:.1f} %", f"{e_ok}/{e_n}", delta_color="off")
        c[1].metric(L["ev_traps"], f"{100 * t_ok / t_n:.0f} %", f"{t_ok}/{t_n}", delta_color="off")
        c[2].metric(L["ev_false"], res["false_refusals"])
        c[3].metric(L["ev_read"], f"{res['readability']['en']['mean']:.0f} / {res['readability']['fr']['mean']:.0f}")
        groups = pd.DataFrame([{"group": g, "correct": ok, "total": n, "rate %": round(100 * ok / n, 1)}
                               for g, (ok, n) in res["by_group"].items()])
        st.bar_chart(groups.set_index("group")["rate %"], horizontal=True)
        st.subheader(L["ev_details"])
        st.dataframe(pd.DataFrame(res["rows"]), width="stretch", hide_index=True)

# ------------------------------------------------------------------ GUIDE
GUIDE = {
    "en": """
**What it does.** Explains one medical word, an abbreviation, or every known term in a short text (for example a line from a
lab report or a discharge letter), in English or French.

**How to use it**
1. Choose your language in the sidebar.
2. Type a word (*HbA1c*), a question (*What does eGFR mean?*) or paste a short text, then press **Explain**.
3. If a word has several meanings (*MS*, *PE*, *discharge*…), click the meaning you want, or write where you saw it in the
   *context* box (*cardiology*, *dentist*…).
4. If the word is misspelt, the closest glossary word is shown or suggested.

**What it will not do.** It does not answer questions about *your* health (“Do I have…?”, “Is my result normal?”,
“What dose should I take?”). It will ask you to see a doctor or pharmacist. If a message looks like an emergency, it shows
emergency numbers.

**Where answers come from.** Only from a glossary of medical terms written in plain language, to be checked by a doctor.
Nothing is generated or guessed. If a word is not in the glossary, the assistant says so.

*For information only — not medical advice.*
""",
    "fr": """
**Ce que fait l'outil.** Il explique un mot médical, une abréviation, ou tous les termes connus d'un court texte (par exemple
une ligne d'un bilan sanguin ou d'un compte rendu de sortie), en français ou en anglais.

**Mode d'emploi**
1. Choisissez la langue dans la barre latérale.
2. Tapez un mot (*HbA1c*), une question (*C'est quoi le DFG ?*) ou collez un court texte, puis cliquez sur **Expliquer**.
3. Si un mot a plusieurs sens (*SEP*, *choc*, *TP*…), cliquez sur le bon sens, ou indiquez où vous l'avez vu dans la case
   *contexte* (*cardiologie*, *dentiste*…).
4. Si le mot est mal orthographié, le mot le plus proche du glossaire est proposé.

**Ce que l'outil ne fait pas.** Il ne répond pas aux questions sur *votre* santé (« Est-ce que j'ai… ? », « Mon résultat
est-il normal ? », « Quelle dose dois-je prendre ? ») et vous invite à consulter un médecin ou un pharmacien. Si un message
ressemble à une urgence, il affiche les numéros d'urgence.

**D'où viennent les réponses.** Uniquement d'un glossaire de termes médicaux rédigés en langage simple, destiné à être
vérifié par un médecin. Rien n'est inventé. Si un mot n'est pas dans le glossaire, l'assistant le dit.

*À titre d'information uniquement — ceci n'est pas un avis médical.*
""",
}
with tab_guide:
    st.markdown(GUIDE[lang])
