"""Module 3 : vocabulaire et dictionnaire boursier."""
import pandas as pd
import streamlit as st

from utils import content, database as db, pdf_generator, ui

FLUX = {
    "Action": "Entreprise -> Actions -> Actionnaire", "Obligation": "Prêteur -> Emprunteur -> \"Coupons + capital\"",
    "Dividende": "Bénéfice -> Dividende -> Actionnaire", "Plus-value": "\"Achat 100\" -> \"Vente 120\" -> \"Gain 20\"",
    "Moins-value": "\"Achat 100\" -> \"Vente 80\" -> \"Perte 20\"", "PER": "\"Cours\" -> \"÷ BPA\" -> PER",
    "SGI": "Vous -> SGI -> BRVM", "IPO": "Entreprise -> \"Offre au public\" -> Cotation",
    "Coupon": "Nominal -> \"x taux\" -> Coupon", "Ordre d'achat": "Acheteur -> SGI -> \"Carnet d'ordres\"",
    "Ordre de vente": "Vendeur -> SGI -> \"Carnet d'ordres\"",
}


def _ouvrir_terme(gid: str) -> None:
    st.session_state["terme"] = gid


def page() -> None:
    ui.entete(3, "maîtriser les mots de la bourse.")
    termes = content.charger("glossaire")
    par_id = {g["id"]: g for g in termes}
    a, b = st.tabs(["📖 Fiches des notions", "🔎 Dictionnaire boursier"])
    with a:
        faits = db.lecons_terminees(ui.util())
        demande = st.session_state.pop("lecon_demandee", None)
        if demande in par_id:
            st.session_state["terme"] = demande
        if st.session_state.get("terme") not in par_id:
            st.session_state["terme"] = termes[0]["id"]
        st.progress(len(faits.intersection(par_id)) / len(termes),
                    f"{len(faits.intersection(par_id))} notion(s) validée(s) sur {len(termes)}")
        gid = st.selectbox("Notion (tapez pour chercher)", list(par_id), key="terme",
                           format_func=lambda i: f"{'✅' if i in faits else '⬜'} {par_id[i]['terme']}")
        g = par_id[gid]
        db.voir_lecon(ui.util(), gid)
        with st.container(border=True):
            st.subheader(f"{g.get('image', '')} {g['terme']}")
            st.markdown(f"**1. Définition simple :** {g['definition']}")
            st.markdown(f"**2. Comme à un débutant :** {g['debutant']}")
            if ui.niveau() == "Avancé" and g.get("avance"):
                st.markdown(f"**🎓 Pour aller plus loin :** {g['avance']}")
            st.info(f"**3. Exemple en FCFA :** {g['exemple']}")
            st.markdown("**4. Illustration**")
            flux = FLUX.get(g["terme"], f"\"Notion : {g['terme']}\" -> \"{g.get('image', '')} à retenir\"")
            st.graphviz_chart('digraph{rankdir=LR; bgcolor="transparent"; node[shape=box style="rounded,filled" '
                              f'fillcolor="#E3EFF9" fontcolor="#102A43"]; edge[color="#12875A"]; {flux}}}')
        ui.quiz_lecon(g)
        ids = list(par_id)
        st.button("Notion suivante ➡️", on_click=_ouvrir_terme, args=(ids[(ids.index(gid) + 1) % len(ids)],))
    with b:
        recherche = st.text_input("Rechercher un mot (puis Entrée)", placeholder="ex. dividende").strip().lower()
        trouves = [g for g in sorted(termes, key=lambda g: g["terme"])
                   if recherche in (g["terme"] + " " + g["definition"]).lower()]
        if trouves:
            st.dataframe(pd.DataFrame(trouves)[["terme", "definition", "exemple"]].rename(columns=str.capitalize),
                         hide_index=True, width="stretch")
        else:
            st.warning("Aucune notion ne correspond à cette recherche.")
        c, d = st.columns(2)
        c.download_button("📄 Glossaire en PDF", lambda: pdf_generator.glossaire_pdf(termes),
                          "glossaire_boursier.pdf", "application/pdf")
        d.download_button("📊 Glossaire en CSV",
                          pd.DataFrame(termes)[["terme", "definition", "debutant", "exemple"]]
                          .to_csv(index=False, sep=";").encode("utf-8-sig"), "glossaire_boursier.csv", "text/csv")
