"""Module 12 : quiz par module, test final sur 100 et attestation."""
import hashlib
import json
import random

import streamlit as st

import config
from utils import content, database as db, pdf_generator, ui
from utils.calculations import maitrise

LIBELLES = {"qcm": "QCM", "vf": "Vrai ou faux", "calcul": "Calcul", "cas": "Étude de cas"}


def banque() -> list[dict]:
    """Toutes les questions : cours, glossaire, banque d'exercices et études de cas."""
    qs = []
    for source, module in ((content.charger("cours"), None), (content.charger("glossaire"), 3)):
        for c in source:
            q = c["question"]
            qs.append({"id": c["id"], "module": module or c["module"], "enonce": q["enonce"], "choix": q["choix"],
                       "reponse": q["reponse"], "explication": q["explication"],
                       "type": "vf" if q["choix"][:2] == ["Vrai", "Faux"] else "qcm"})
    qs += content.charger("quiz")
    qs += [{"id": c["id"], "module": 11, "type": "cas", "enonce": c["situation"], "valeur": c["valeur"],
            "tolerance": c["tolerance"], "explication": c["correction"]} for c in content.charger("exercices")]
    return qs


def tirer(qs: list[dict], graine: int, nb: int) -> list[dict]:
    """Au moins une question par module, des calculs et des études de cas, puis complément au hasard."""
    r = random.Random(graine)
    choisies = {}
    for m in range(1, 10):
        dispo = [q for q in qs if q["module"] == m]
        if dispo:
            q = r.choice(dispo)
            choisies[q["id"]] = q
    for type_ in ("calcul", "calcul", "cas", "cas", "vf"):
        dispo = [q for q in qs if q["type"] == type_ and q["id"] not in choisies]
        if dispo:
            q = r.choice(dispo)
            choisies[q["id"]] = q
    reste = [q for q in qs if q["id"] not in choisies]
    for q in r.sample(reste, max(0, min(nb - len(choisies), len(reste)))):
        choisies[q["id"]] = q
    liste = list(choisies.values())[:nb]
    r.shuffle(liste)
    return liste


def juste(q: dict, rep) -> bool:
    if rep is None:
        return False
    if q["type"] in ("calcul", "cas"):
        return abs(rep - q["valeur"]) <= q.get("tolerance", 0.01)
    return rep == q["reponse"]


def questionnaire(qs: list[dict], cle: str, enregistrer: str) -> None:
    """Affiche un formulaire, corrige et enregistre la note sur 100."""
    with st.form(cle):
        reponses = {}
        for i, q in enumerate(qs, 1):
            st.markdown(f"**{i}. [{LIBELLES[q['type']]}]** {q['enonce']}")
            k = f"{cle}_{q['id']}"
            if q["type"] in ("calcul", "cas"):
                reponses[q["id"]] = st.number_input(f"Réponse {i} (nombre) {q.get('unite', '')}", value=None,
                                                    format="%.2f", key=k)
            else:
                reponses[q["id"]] = st.radio(f"Réponse {i}", ui.ordre_choix(q["id"], q["choix"]), index=None,
                                             format_func=lambda j, c=q["choix"]: c[j], key=k,
                                             label_visibility="collapsed")
        valide = st.form_submit_button("Terminer et voir ma note", type="primary")
    if not valide:
        return
    vides = sum(v is None for v in reponses.values())
    if vides:
        st.warning(f"Il reste {vides} question(s) sans réponse. Complétez-les puis validez à nouveau.")
        return
    bons = [q for q in qs if juste(q, reponses[q["id"]])]
    note = 100 * len(bons) / len(qs)
    rates = [q for q in qs if q not in bons]
    revoir = sorted({q["module"] for q in rates})
    db.ajouter_resultat(ui.util(), enregistrer, note, {"revoir": revoir})

    st.header(f"Votre note : {note:.0f}/100 — {maitrise(note)}")
    st.markdown(f"✅ **{len(bons)} bonne(s) réponse(s)** · ❌ **{len(rates)} mauvaise(s) réponse(s)**")
    if revoir:
        st.warning("**Modules à revoir :** " + ", ".join(f"{m}. {config.MODULES[m][1]}" for m in revoir))
    for i, q in enumerate(qs, 1):
        ok = q in bons
        attendu = f"{q['valeur']:g}" if q["type"] in ("calcul", "cas") else q["choix"][q["reponse"]]
        with st.expander(f"{'✅' if ok else '❌'} Question {i} : {q['enonce'][:90]}", expanded=not ok):
            st.markdown(f"**Réponse attendue :** {attendu}")
            st.markdown(q["explication"])


def _nouveau_test() -> None:
    st.session_state["graine_final"] = random.randrange(1, 10**9)
    for k in [k for k in st.session_state if str(k).startswith("final_")]:
        del st.session_state[k]


def page() -> None:
    ui.entete(12, "mesurer son niveau et obtenir une attestation pédagogique.")
    qs = banque()
    a, b, c = st.tabs(["📝 Quiz par module", "🏁 Test final", "🎓 Attestation"])
    with a:
        m = st.selectbox("Module", [n for n in config.MODULES if any(q["module"] == n for q in qs)],
                         format_func=lambda n: f"{n}. {config.MODULES[n][1]}")
        questionnaire([q for q in qs if q["module"] == m], f"mod{m}", f"module:{m}")
    with b:
        if "graine_final" not in st.session_state:
            _nouveau_test()
        st.markdown(f"**{config.NB_QUESTIONS_FINAL} questions**, note sur 100. Seuil de réussite : "
                    f"**{config.SEUIL_REUSSITE}/100**.")
        st.button("🔄 Tirer un nouveau test", on_click=_nouveau_test)
        graine = st.session_state["graine_final"]
        questionnaire(tirer(qs, graine, config.NB_QUESTIONS_FINAL), f"final_{graine}", "final")
    with c:
        av = ui.avancement()
        note = av["meilleure_note"]
        part = av["part_cours"]
        st.markdown(f"""| Attestation | Critères (tous obligatoires) |
|---|---|
| **Réussite** | test final ≥ {config.SEUIL_REUSSITE}/100 **et** ≥ {config.PART_COURS_REUSSITE:.0%} des cours et notions validés |
| **Participation** | test final passé **et** ≥ {config.PART_COURS_PARTICIPATION:.0%} des cours et notions validés |""")
        st.markdown(f"Votre situation : **{part:.0%}** des cours validés ; meilleure note : "
                    f"**{'aucune' if note is None else f'{note:.0f}/100'}**.")
        type_ = None
        if note is not None and part >= config.PART_COURS_REUSSITE and note >= config.SEUIL_REUSSITE:
            type_ = "réussite"
        elif note is not None and part >= config.PART_COURS_PARTICIPATION:
            type_ = "participation"
        if not type_:
            st.info("Les critères ne sont pas encore remplis.")
        elif ui.util().startswith("invite-"):
            st.warning("Créez un profil (menu latéral) pour que l'attestation porte votre nom.")
        else:
            code = hashlib.sha256(json.dumps([ui.util(), type_, note]).encode()).hexdigest()[:10].upper()
            st.success(f"Vous avez droit à une attestation de {type_}.")
            st.download_button("📜 Télécharger mon attestation",
                               lambda: pdf_generator.attestation_pdf(ui.util(), type_, note, part, code),
                               f"attestation_{type_}.pdf", "application/pdf")
