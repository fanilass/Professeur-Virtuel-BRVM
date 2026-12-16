"""Module 2 : comprendre la BRVM."""
import streamlit as st

from config import DOSSIER_ASSETS
from utils import charts, ui


def page() -> None:
    ui.entete(2, "connaître le marché financier régional de l'UEMOA.")
    a, b = st.tabs(["📚 Cours", "🌍 Carte et fonctionnement"])
    with b:
        st.plotly_chart(charts.carte_uemoa(), width="stretch")
        st.markdown("**Pays :** Bénin · Burkina Faso · Côte d'Ivoire · Guinée-Bissau · Mali · Niger · Sénégal · Togo")
        st.image(str(DOSSIER_ASSETS / "illustrations" / "circuit_ordre.svg"), width="stretch")
    with a:
        ui.parcours_lecons(2)
    st.caption("Repères vérifiés en décembre 2026 (brvm.org, AMF-UMOA, DC/BR). Les règles évoluent : "
               "contrôlez toujours la version en vigueur.")
