"""Point d'entrée : streamlit run app.py"""
import uuid

import streamlit as st

import config
from modules import (accueil, actions_dividendes, administration, analyse_financiere, brvm, cas_pratiques,
                     decouverte_bourse, indices, investir, mobile, obligations, outils, portefeuille, professeur,
                     progression, quiz, simulateur, vocabulaire)
from utils import database as db, ui

st.set_page_config(page_title="Mon Professeur de Bourse", page_icon=str(config.DOSSIER_ASSETS / "logo.png"), layout="wide")

st.markdown("""<style>
@media (max-width: 760px) {
  .block-container { padding: 1rem 1rem 3rem; }
  h1 { font-size: 1.65rem !important; line-height: 1.25 !important; }
  h2 { font-size: 1.35rem !important; }
  h3 { font-size: 1.15rem !important; }
  div[data-testid="stButton"] button, div[data-testid="stDownloadButton"] button,
  div[data-testid="stFormSubmitButton"] button { min-height: 2.75rem; }
  div[data-testid="stHorizontalBlock"] { gap: .65rem; }
  [data-testid="stDataFrame"] { overflow-x: auto; }
}
</style>""", unsafe_allow_html=True)

db.initialiser()
st.session_state.setdefault("util", f"invite-{uuid.uuid4().hex[:12]}")

PAGES_MODULES = {
    1: decouverte_bourse, 2: brvm, 3: vocabulaire, 4: actions_dividendes, 5: obligations, 6: investir,
    7: analyse_financiere, 8: indices, 9: portefeuille, 10: simulateur, 11: cas_pratiques, 12: quiz,
}


def _page(fonction, titre, cle, icone, defaut=False):
    return st.Page(fonction, title=titre, url_path=cle, icon=icone, default=defaut)


pages = {"accueil": _page(accueil.page, "Accueil", "accueil", "🏠", True),
         "professeur": _page(professeur.page, "Pose ta question", "professeur", "👨🏾‍🏫"),
         "mobile": _page(mobile.page, "Installer sur mobile", "mobile", "📱")}
for n, (cle, titre, icone) in config.MODULES.items():
    pages[cle] = _page(PAGES_MODULES[n].page, f"{n}. {titre}", cle, icone)
pages["outils"] = _page(outils.page, "Recherche et outils", "outils", "🧰")
pages["progression"] = _page(progression.page, "Ma progression", "progression", "📊")
pages["administration"] = _page(administration.page, "Administration", "administration", "🔐")
st.session_state["_pages"] = pages

page = st.navigation({
    "Espace apprenant": [pages["accueil"], pages["professeur"], pages["progression"], pages["outils"], pages["mobile"]],
    "Parcours": [pages[c] for c, _, _ in config.MODULES.values()],
    "Gestion": [pages["administration"]],
}, expanded=True)

st.logo(str(config.DOSSIER_ASSETS / "logo.png"), size="large")
with st.sidebar:
    invite = st.session_state["util"].startswith("invite-")
    with st.expander("👤 Mon profil" if invite else f"👤 {st.session_state['util']}"):
        if invite:
            with st.form("profil"):
                nom = st.text_input("Nom ou pseudonyme")
                code = st.text_input("Code personnel (4 caractères min.)", type="password")
                if st.form_submit_button("Créer / ouvrir mon profil"):
                    try:
                        identifiant = db.ouvrir_profil(nom, code)
                    except ValueError as err:
                        st.error(str(err))
                    else:
                        if not db.lecons_terminees(identifiant):
                            db.transferer(st.session_state["util"], identifiant)
                        st.session_state["util"] = identifiant
                        st.rerun()
            st.caption("Sans profil, votre progression est perdue à la fermeture de l'onglet.")
        elif st.button("Se déconnecter"):
            st.session_state.clear()
            st.rerun()

    u = st.session_state["util"]
    if st.session_state.get("_niveau_de") != u or "niveau" not in st.session_state:
        st.session_state["niveau"] = db.lire(u, "niveau", config.NIVEAUX[0])
        st.session_state["_niveau_de"] = u
    if st.session_state["niveau"] not in config.NIVEAUX:
        st.session_state["niveau"] = config.NIVEAUX[0]
    st.selectbox("🎚️ Niveau d'explication", config.NIVEAUX, key="niveau")
    db.ecrire(u, "niveau", st.session_state["niveau"])
    av = ui.avancement()
    st.progress(av["part_cours"], f"Progression : {av['part_cours']:.0%}")
    st.caption("Pour installer l’accès sur téléphone : ouvrez « Installer sur mobile » dans ce menu.")

page.run()
