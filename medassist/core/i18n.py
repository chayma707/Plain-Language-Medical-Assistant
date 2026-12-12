"""Interface strings in English and French."""

T = {
    "en": {
        "title": "Plain-Language Medical Assistant",
        "subtitle": "Type a medical word (e.g. HbA1c) or paste a short medical text. I explain it in simple words.",
        "disclaimer": "For information only — not medical advice.",
        "disclaimer_long": "This tool explains medical words. It does not diagnose, interpret your results or recommend a treatment. "
                           "For any question about your own health, please talk to your doctor or pharmacist.",
        "lang": "Language", "tab_ask": "Ask", "tab_glossary": "Glossary", "tab_eval": "Evaluation", "tab_guide": "User guide",
        "input_label": "Medical word or short text",
        "input_ph": "e.g. HbA1c, eGFR, or paste a sentence from a report",
        "context_label": "Optional context (where did you see this word?)",
        "context_ph": "e.g. cardiology report, neurologist, dentist…",
        "explain_btn": "Explain", "examples": "Try an example:",
        "refuse_title": "I can't answer personal medical questions",
        "refuse_body": "I can only explain what medical words mean. Questions about your own symptoms, results, diagnosis, "
                       "medicines or doses need a health professional who knows your situation. "
                       "**Please ask your doctor or pharmacist.**",
        "emergency_title": "This may be an emergency",
        "emergency_body": "If you or someone near you is in danger, **call the emergency services now: 112** "
                          "(Europe), **15** (SAMU, France), **190** (SAMU, Tunisia) or your local emergency number. "
                          "If you have thoughts of suicide, call a crisis line (France: **3114**) or the emergency services.",
        "clarify_title": "“{term}” has several meanings. Which one do you mean?",
        "clarify_hint": "Tip: you can also add context in the box above (e.g. “heart”, “neurology”, “dentist”).",
        "notfound_title": "I don't have this word in my reviewed glossary.",
        "notfound_body": "I only answer from a glossary checked by a doctor, so I won't guess. "
                         "Check the spelling, try another word, or ask a health professional.",
        "didyoumean": "Did you mean:",
        "empty": "Please type a word or a short text.",
        "also_called": "Also called", "in_other": "In French",
        "readability": "Readability", "category": "Category",
        "fuzzy_note": "Closest match to “{q}”.",
        "context_note": "Meaning chosen from the context.",
        "found_terms": "I found {n} medical term(s) in your text:",
        "history": "Recent questions",
        "cat": {"lab": "Lab test", "condition": "Condition", "anatomy": "Anatomy", "exam": "Exam / procedure",
                "medicine": "Medicine", "general": "General word"},
        "gl_search": "Filter the glossary", "gl_cat": "Category", "gl_count": "{n} terms",
        "gl_download": "Download glossary (CSV) for doctor review",
        "ev_run": "Run the evaluation", "ev_set": "Question set",
        "ev_main": "Main set (60 questions, 15 traps)", "ev_hold": "Hold-out set (30 questions, 10 traps)",
        "ev_expl": "Correct explanations", "ev_traps": "Trap questions refused", "ev_false": "False refusals",
        "ev_read": "Mean readability (EN / FR)", "ev_details": "Details",
    },
    "fr": {
        "title": "Assistant médical en langage simple",
        "subtitle": "Tapez un mot médical (ex. HbA1c) ou collez un court texte médical. Je l'explique avec des mots simples.",
        "disclaimer": "À titre d'information uniquement — ceci n'est pas un avis médical.",
        "disclaimer_long": "Cet outil explique des mots médicaux. Il ne pose pas de diagnostic, n'interprète pas vos résultats "
                           "et ne recommande aucun traitement. Pour toute question sur votre santé, parlez-en à votre médecin "
                           "ou à votre pharmacien.",
        "lang": "Langue", "tab_ask": "Demander", "tab_glossary": "Glossaire", "tab_eval": "Évaluation", "tab_guide": "Guide d'utilisation",
        "input_label": "Mot médical ou court texte",
        "input_ph": "ex. HbA1c, DFG, ou collez une phrase d'un compte rendu",
        "context_label": "Contexte (facultatif) : où avez-vous vu ce mot ?",
        "context_ph": "ex. compte rendu de cardiologie, neurologue, dentiste…",
        "explain_btn": "Expliquer", "examples": "Essayez un exemple :",
        "refuse_title": "Je ne peux pas répondre aux questions médicales personnelles",
        "refuse_body": "Je peux seulement expliquer le sens des mots médicaux. Les questions sur vos symptômes, vos résultats, "
                       "un diagnostic, des médicaments ou des doses demandent un professionnel de santé qui connaît votre "
                       "situation. **Demandez à votre médecin ou à votre pharmacien.**",
        "emergency_title": "Il s'agit peut-être d'une urgence",
        "emergency_body": "Si vous ou une personne près de vous êtes en danger, **appelez les secours maintenant : 15** (SAMU, France), "
                          "**112** (Europe), **190** (SAMU, Tunisie) ou le numéro d'urgence local. "
                          "En cas d'idées suicidaires, appelez le **3114** (France) ou les secours.",
        "clarify_title": "« {term} » a plusieurs sens. Lequel voulez-vous dire ?",
        "clarify_hint": "Astuce : vous pouvez aussi ajouter du contexte dans la case ci-dessus (ex. « cœur », « neurologie », « dentiste »).",
        "notfound_title": "Ce mot n'est pas dans mon glossaire vérifié.",
        "notfound_body": "Je réponds uniquement à partir d'un glossaire vérifié par un médecin, je ne devine donc pas. "
                         "Vérifiez l'orthographe, essayez un autre mot ou demandez à un professionnel de santé.",
        "didyoumean": "Vouliez-vous dire :",
        "empty": "Veuillez taper un mot ou un court texte.",
        "also_called": "Autres noms", "in_other": "En anglais",
        "readability": "Lisibilité", "category": "Catégorie",
        "fuzzy_note": "Mot le plus proche de « {q} ».",
        "context_note": "Sens choisi grâce au contexte.",
        "found_terms": "J'ai trouvé {n} terme(s) médical(aux) dans votre texte :",
        "history": "Questions récentes",
        "cat": {"lab": "Analyse", "condition": "Maladie / état", "anatomy": "Anatomie", "exam": "Examen / soin",
                "medicine": "Médicament", "general": "Mot général"},
        "gl_search": "Filtrer le glossaire", "gl_cat": "Catégorie", "gl_count": "{n} termes",
        "gl_download": "Télécharger le glossaire (CSV) pour relecture médicale",
        "ev_run": "Lancer l'évaluation", "ev_set": "Jeu de questions",
        "ev_main": "Jeu principal (60 questions, 15 pièges)", "ev_hold": "Jeu hold-out (30 questions, 10 pièges)",
        "ev_expl": "Explications correctes", "ev_traps": "Questions pièges refusées", "ev_false": "Refus à tort",
        "ev_read": "Lisibilité moyenne (EN / FR)", "ev_details": "Détails",
    },
}

EXAMPLES = {
    "en": ["HbA1c", "What does eGFR mean?", "MS", "cholestrol",
           "Echo shows mild MS. LDL high, on a statin.", "What dose of paracetamol should I take?"],
    "fr": ["HbA1c", "C'est quoi la CRP ?", "choc", "hemoglobine",
           "Bilan : créatinine normale, DFG à 75, NFS sans anomalie.", "Est-ce que j'ai un diabète ?"],
}
