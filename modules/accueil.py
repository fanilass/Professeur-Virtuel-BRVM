"""Page d'accueil : présentation, parcours et progression."""
import streamlit as st

from config import MODULES, SOUS_TITRE, TITRE
from utils import content, database as db, ui


def page() -> None:
    st.title(f"🎓 {TITRE}")
    st.subheader(SOUS_TITRE)
    nom = "" if ui.util().startswith("invite-") else f" {ui.util()}"
    with st.container(border=True):
        st.markdown(f"### 👨🏾‍🏫 Bienvenue{nom} !\nJe suis votre **professeur de bourse numérique**. Nous allons "
                    "avancer pas à pas, avec des mots simples, des exemples en FCFA et des exercices. Aucune "
                    "connaissance préalable n'est nécessaire.")
        a, b, c = st.columns(3)
        derniere = db.historique(ui.util(), 1)
        titres = content.titres()
        cible = derniere[0]["lecon"] if derniere and derniere[0]["lecon"] in titres else None
        if a.button("Reprendre mon apprentissage" if cible else "Commencer mon apprentissage",
                    type="primary", width="stretch"):
            if cible:
                st.session_state["lecon_demandee"] = cible
                ui.aller(MODULES[titres[cible][0]][0])
            ui.aller("decouverte")
        if b.button("🎮 Simulateur de bourse", width="stretch"):
            ui.aller("simulateur")
        if c.button("📝 Quiz et test final", width="stretch"):
            ui.aller("evaluation")

    av = ui.avancement()
    a, b, c = st.columns(3)
    a.metric("Progression des cours", f"{av['part_cours']:.0%}", border=True)
    b.metric("Modules terminés", f"{av['termines']} / 12", border=True)
    c.metric("Meilleure note au test final",
             "—" if av["meilleure_note"] is None else f"{av['meilleure_note']:.0f}/100", border=True)
    st.progress(av["part_cours"], "Barre de progression de l'apprentissage")
    st.markdown(f"**Dernier cours consulté :** {titres[cible][1] if cible else 'aucun pour le moment'}")

    st.header("🗺️ Votre parcours de formation")
    colonnes = st.columns(3)
    for i, (n, (cle, titre, icone)) in enumerate(MODULES.items()):
        fait, total = av["detail"].get(n, (0, 1))
        with colonnes[i % 3].container(border=True):
            st.markdown(f"**{icone} {n}. {titre}**")
            st.progress(min(fait / max(total, 1), 1.0), "Terminé ✅" if fait >= total else f"{fait}/{total}")
            if st.button("Ouvrir", key=f"ouvrir_{cle}", width="stretch"):
                ui.aller(cle)
    st.caption("⚠️ Application éducative : elle ne fournit aucun conseil en investissement et ne passe aucun "
               "ordre réel.")
