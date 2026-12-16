"""Espace « Pose ta question au professeur »."""
import streamlit as st

from config import MODULES
from utils import tutor, ui

SUGGESTIONS = ["Qu'est-ce qu'un dividende ?", "Une action coûte 5 000 FCFA et donne 400 FCFA de dividende : "
               "quel rendement ?", "Comment passer un ordre d'achat ?", "Le dividende est-il garanti ?"]


def _secret(cle: str, defaut: str = "") -> str:
    try:
        return str(st.secrets.get(cle, defaut))
    except (FileNotFoundError, KeyError):
        return defaut


def _poser(question: str) -> None:
    st.session_state["a_poser"] = question


def page() -> None:
    st.title("👨🏾‍🏫 Pose ta question au professeur")
    cle = _secret("ANTHROPIC_API_KEY")
    ia = False
    if cle:
        ia = st.toggle("Utiliser l'assistant IA (votre question est envoyée à l'API Anthropic)", value=False)
    else:
        st.caption("Mode pédagogique sans API : les réponses viennent uniquement des cours de l'application.")
    st.caption(f"Niveau d'explication : **{ui.niveau()}** (modifiable dans le menu latéral).")
    cols = st.columns(2)
    for i, s in enumerate(SUGGESTIONS):
        cols[i % 2].button(s, key=f"sug{i}", on_click=_poser, args=(s,), width="stretch")

    historique = st.session_state.setdefault("discussion", [])
    question = st.chat_input("Écrivez votre question…", max_chars=2000) or st.session_state.pop("a_poser", None)
    if question and question.strip():
        with st.spinner("Le professeur réfléchit…"):
            if ia:
                rep = tutor.repondre_ia(question, ui.niveau(), cle, _secret("ANTHROPIC_MODEL", "claude-sonnet-5"))
            else:
                rep = tutor.repondre_hors_ligne(question, ui.niveau())
        historique.append((question, rep))

    for i, (q, rep) in enumerate(historique):
        with st.chat_message("user"):
            st.write(q)
        with st.chat_message("assistant", avatar="👨🏾‍🏫"):
            st.markdown(rep["texte"])
            if rep["mode"] == "ia":
                st.caption("Réponse générée par une IA : vérifiez les informations importantes.")
            if rep["exercice"]:
                st.markdown(f"✏️ **Exercice complémentaire :** {rep['exercice']}")
            for m in rep["modules"][:3]:
                if st.button(f"➡️ Module {m} : {MODULES[m][1]}", key=f"vers_{i}_{m}"):
                    ui.aller(MODULES[m][0])
    if historique:
        st.button("Effacer la conversation", on_click=historique.clear)
