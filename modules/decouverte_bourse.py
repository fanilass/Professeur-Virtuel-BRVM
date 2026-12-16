"""Module 1 : découvrir la bourse."""
import streamlit as st

from config import DOSSIER_ASSETS
from utils import ui


def page() -> None:
    ui.entete(1, "comprendre ce qu'est la bourse et pourquoi elle existe.")
    with st.expander("🖼️ Illustration : marché primaire et marché secondaire"):
        st.image(str(DOSSIER_ASSETS / "illustrations" / "marches.svg"), width="stretch")
    ui.parcours_lecons(1)
