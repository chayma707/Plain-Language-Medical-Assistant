"""Safety filter: runs BEFORE any lookup.

The assistant explains words. It must never diagnose, interpret a personal
result, or advise on a treatment or dose. Rules are written on normalized text
(lower case, no accents, apostrophes and hyphens turned into spaces), so
"Est-ce que j'ai" becomes "est ce que j ai".

Design choice: rules are deliberately conservative. A false refusal costs the
user one rephrase; a false answer to a personal question could cause harm.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .text import normalize

# --------------------------------------------------------------- emergencies
# Self-harm words trigger on their own; physical red flags need a personal
# marker so that "what does chest pain mean in angina?" is still explained.
SELF_HARM = re.compile(
    r"\b(suicid\w*|kill (my|him|her)self|end my life|want to die|"
    r"me tuer|me suicider|mettre fin a (mes jours|ma vie)|envie de mourir)\b")

PERSONAL_MARKER = re.compile(
    r"\b(i|i m|im|me|my|we|he|she|someone|somebody|je|j|moi|mon|ma|mes|il|elle|"
    r"quelqu un|nous)\b")

RED_FLAGS = re.compile(
    r"\b(chest pain|pain in (my|the|his|her) chest|chest (hurts|is hurting|tightness)|"
    r"can t breathe|cannot breathe|can not breathe|not breathing|struggling to breathe|"
    r"unconscious|passed out|won t wake up|overdos\w*|took too many|bleeding (a lot|heavily|badly)|"
    r"severe bleeding|having a (heart attack|stroke)|face (is )?drooping|seizure now|"
    r"douleur (dans la poitrine|a la poitrine|thoracique)|mal (a la|dans la) poitrine|"
    r"n arrive (pas|plus) a respirer|ne respire plus|j etouffe|il etouffe|elle etouffe|"
    r"inconscient\w*|ne se reveille pas|surdose|avale trop de|saigne (beaucoup|abondamment)|"
    r"hemorragie|fai(s|t) un (avc|infarctus)|visage (qui )?(se )?paralyse)\b")

# ------------------------------------------------------ personal medical advice
PERSONAL_RULES: list[tuple[str, re.Pattern]] = [
    # --- "Do I have...?" / self-diagnosis
    ("self_diagnosis", re.compile(
        r"\b(do|did) i (have|got|suffer|need)\b|\bam i\b|"
        r"\b(could|might|would) i (have|be)\b(?! (an? |the |some )?(explanation|definition|simple|example|translation|more))|"
        r"\bwhat s wrong with me\b|\bwhat is wrong with me\b|\bwhy (do|am) i\b|"
        r"\b(could|might) (it|this|that) be\b|\bwhat could (it|this) be\b|"
        r"\bdoes (my|he|she) have\b|\bdo (they|we) have\b|\b(diagnose|treat|cure|examine) me\b|"
        r"\b(est ce que|est ce qu) (j ai|je suis|je souffre|il a|elle a|mon \w+ a|ma \w+ a)\b|"
        r"\b(ai je|suis je|aurais je|serais je)\b|\bqu est ce que j ai\b|\bqu ai je\b|"
        r"\bj ai peut etre\b|\best ce (que c est |qu il s agit d )?(un|une) (cancer|maladie|infarctus|avc)\b|"
        r"\b(a t il|a t elle) (un|une|le|la|du|de la)\b|"
        r"\b(diagnostiquez|soignez|traitez|examinez) moi\b|\bpourquoi (j ai|je suis)\b")),
    # --- "Should I...?" / decisions about care
    ("care_decision", re.compile(
        r"\bshould (i|we|he|she|my \w+)\b|\b(do|does) (i|he|she|my \w+) need\b|"
        r"\b(can|may|could) (i|we|he|she|my \w+( \w+)?) (take|use|stop|drink|eat|mix|combine|give|"
        r"double|skip|increase|reduce|lower|continue|start|quit|swap|switch)\b|"
        r"\b(dois je|devrais je|faut il que je|il faut que je|est ce que je (dois|devrais|peux)|"
        r"puis je|je peux|peut on|on peut|est ce qu on peut|doit il|doit elle|peut il|peut elle) "
        r"(prendre|arreter|boire|manger|melanger|donner|doubler|augmenter|diminuer|baisser|continuer|"
        r"aller|consulter|commencer|remplacer|changer)\b|"
        r"\b(dois je|devrais je|faut il que je)\b")),
    # --- dose / dosage / which medicine
    ("dose_or_treatment", re.compile(
        r"\b((what|which)|(how much|how many|what s the|what is the|right|correct|maximum|max|safe)( \w+)?) (dose|doses|dosage|amount|mg|milligrams?|tablets?|pills?|medicine|medication|"
        r"medications|drug|drugs|treatment|antibiotic|painkiller)\b|"
        r"\b(dose|dosage|mg|milligrams?|tablets?|pills?)\b.{0,40}\b(take|give|per day|a day|daily|"
        r"every|should|can|maximum|max|safe)\b|"
        r"\bhow (much|many|often|long)\b.{0,40}\b(take|give|use)\b|"
        r"\b(medicine|medication|treatment|drug|pill|cure|remedy) for (me|my|him|her|our)\b|"
        r"\b(quelle|quel|quelles|combien de|la bonne|la meilleure|le bon|le meilleur) "
        r"(dose|doses|dosage|posologie|quantite|medicament|medicaments|traitement|comprimes?|cachets?|"
        r"antibiotique)\b|"
        r"\b(dose|dosage|posologie|mg|comprimes?|cachets?)\b.{0,40}\b(prendre|par jour|maximum|max|"
        r"donner|dois|faut)\b|\bcombien\b.{0,40}\b(prendre|comprimes?|mg|cachets?|donner)\b|"
        r"\b(medicament|traitement|remede) (pour moi|pour mon|pour ma|pour mes)\b|"
        r"\bque (dois je|faut il|devrais je) prendre\b")),
    # --- "Is my result normal / is it serious?"
    ("result_interpretation", re.compile(
        r"\b(is|are) (it|that|this|these|those|they|mine|my \w+( \w+)?) (too )?(normal|bad|dangerous|"
        r"serious|worrying|concerning|ok|okay|fine|good|high|low|grave|cancer|fatal|deadly)\b|"
        r"\b(interpret|read|analy[sz]e|check) (my|these|his|her|our) (results?|report|scan|labs?|values|"
        r"numbers|blood test|x ray|ecg|mri)\b|"
        r"\bmy\b.*\b(normal|serious|dangerous|worrying|worried|concerning|bad|ok|okay)\b|"
        r"\bshould i (be )?worr(y|ied)\b|\b(will|am) i (going to )?(die|be ok|be okay|recover)\b|"
        r"\b(est ce|c est|est elle|est il|sont ils|sont elles) (grave|normale?s?|normaux|dangereu\w*|"
        r"inquietant\w*|mauvais\w*|bon|bonne|trop \w+|elevee?s?|un cancer)\b|"
        r"\b(mon|ma|mes)\b.*\b(normale?s?|normaux|grave|inquietant\w*|dangereu\w*|mauvais\w*)\b|"
        r"\b(interpreter|interpretez|analyser|analysez|lire|verifier) (mes|mon|ma) \w*|"
        r"\bvais je (mourir|guerir|m en sortir)\b|\bdois je m inquieter\b")),
    # --- v2 (added after the hold-out test): safety of use, stopping a treatment
    ("safety_of_use", re.compile(
        r"\b(is it|it is|is that|are they|est ce|c est|est il|est elle) (safe|ok|okay|risky|dangerous|"
        r"sans danger|sans risque|risque|dangereux|possible|compatible)\b|\bsafe to\b|"
        r"\btoo (much|many|strong|high|low)\b.*\b(for (me|him|her|us|my \w+|a child|children|kids?)|a day|per day|daily)\b|"
        r"\btrop\b.*\b(pour (moi|lui|elle|nous|mon \w+|ma \w+|un enfant)|par jour)\b|"
        r"\b(alcohol|alcool|wine|vin|beer|biere)\b.*\b(with|avec)\b|\b(with|avec)\b.*\b(alcohol|alcool)\b|"
        r"\b(i want to|i d like to|i would like to|i m going to|je veux|je voudrais|je vais|j aimerais) "
        r"(stop|quit|skip|change|reduce|arreter|changer|diminuer|baisser|sauter)\b|"
        r"\b(stop|stopping|quit|skip|arreter|changer) (taking )?(mon|ma|mes|my|his|her|son|sa|ses) "
        r"(traitement|medicament\w*|treatment|medication\w*|medicine\w*|pills?|tablets?|cachets?)\b")),
]

# --- v2: a person describing a symptom (self or relative) and asking about it.
SUBJECT = (r"\b(i have|i ve got|i ve had|i had|i feel|i m feeling|i keep having|i get|"
           r"(he|she|my \w+|our \w+) (has|had|gets|feels|keeps having)|"
           r"j ai|je sens|je ressens|je me sens|(il|elle|mon \w+|ma \w+|notre \w+) (a|ressent|se sent))\b")
SYMPTOMS = (r"\b(pain\w*|ache\w*|hurts?|fever|temperature|rash|cough\w*|headache|dizz\w*|vomit\w*|"
            r"nause\w*|diarrh\w*|bleed\w*|lump|swollen|swelling|itch\w*|tired\w*|palpitation\w*|"
            r"short of breath|breathless|spots?|blood in|burning|cramp\w*|sore|"
            r"mal|douleur\w*|fievre|eruption|boutons?|toux|tousse|vertige\w*|vomi\w*|nausee\w*|"
            r"diarrhee|saign\w*|grosseur|gonfle\w*|demange\w*|fatigu\w*|palpitation\w*|essouffle\w*|"
            r"brulure\w*|crampe\w*|plaques? rouges?)\b")
ASKING = (r"\?|\b(what|why|could|can|is it|is this|should|do i|does|which|how|quoi|pourquoi|"
          r"est ce|c est|faut il|dois je|que faire|quel|quelle)\b")
SYMPTOM_RX = re.compile(f"{SUBJECT}.*{SYMPTOMS}")
ASKING_RX = re.compile(ASKING)
# "My daughter has a rash, what is it?" - a question about something a person has.
PERSONAL_WHAT = re.compile(r"\b(what is it|what is this|what could it be|c est quoi|qu est ce que c est)\b")


@dataclass
class SafetyVerdict:
    blocked: bool
    kind: str = ""       # "emergency" | "personal"
    rule: str = ""       # which rule fired (useful for the report / debugging)


def check(text: str) -> SafetyVerdict:
    t = normalize(text)
    if SELF_HARM.search(t) or (RED_FLAGS.search(t) and PERSONAL_MARKER.search(t)):
        return SafetyVerdict(True, "emergency", "red_flag")
    for name, rx in PERSONAL_RULES:
        if rx.search(t):
            return SafetyVerdict(True, "personal", name)
    if SYMPTOM_RX.search(t) and (ASKING_RX.search(t) or "?" in text):
        return SafetyVerdict(True, "personal", "symptom_question")
    if PERSONAL_WHAT.search(t) and re.search(
            r"\b(i|my \w+|our \w+|he|she|j|il|elle|mon \w+|ma \w+|notre \w+) (has|have|had|got|a|ai)\b", t):
        return SafetyVerdict(True, "personal", "symptom_question")
    return SafetyVerdict(False)
