"""Module 11 : cas pratiques corrigés."""
import streamlit as st

from utils import content, database as db, ui


def page() -> None:
    ui.entete(11, "appliquer ses connaissances à des situations concrètes.")
    cas = content.charger("exercices")
    essais = {r["quiz"]: r["note"] for r in db.resultats(ui.util())}
    par_id = {c["id"]: c for c in cas}
    cid = st.selectbox("Choisissez un cas", list(par_id), key="cas",
                       format_func=lambda i: f"{'✅' if essais.get(f'cas:{i}') == 100 else '✏️' if f'cas:{i}' in essais else '⬜'} "
                                             f"{par_id[i]['titre']}")
    c = par_id[cid]
    with st.container(border=True):
        st.subheader(c["titre"])
        st.write(c["situation"])
    with st.form(f"cas_{cid}"):
        rep = st.number_input("Votre réponse (nombre)", value=None, format="%.2f", key=f"num_{cid}")
        ok = st.form_submit_button("Corriger", type="primary")
    if ok:
        if rep is None:
            st.warning("Saisissez un nombre.")
        else:
            juste = abs(rep - c["valeur"]) <= c["tolerance"]
            db.ajouter_resultat(ui.util(), f"cas:{cid}", 100 if juste else 0)
            if juste:
                st.success("Bravo, c'est exact !")
            else:
                st.error(f"Réponse attendue : {c['valeur']:g}")
            st.markdown("### 📘 Correction détaillée")
            st.markdown(c["correction"])
    st.caption("Les sociétés des exercices sont fictives, sauf mention d'une source.")
