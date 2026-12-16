"""Module 4 : actions, dividendes et calculateur."""
import streamlit as st

from utils import charts, ui
from utils.calculations import dividendes, fcfa, pct


def page() -> None:
    ui.entete(4, "comprendre ce que l'on possède avec une action et ce qu'elle peut rapporter.")
    a, b = st.tabs(["📚 Cours", "🧮 Calculateur de dividendes"])
    with b:
        c1, c2, c3 = st.columns(3)
        nb = c1.number_input("Nombre d'actions", 1, 10_000_000, 100)
        prix = c2.number_input("Prix d'achat (FCFA)", 1.0, 1e8, 5000.0, step=100.0)
        dpa = c3.number_input("Dividende par action (FCFA)", 0.0, 1e7, 400.0, step=10.0)
        var = st.slider("Hypothèse de variation du cours (%)", -80, 100, 0)
        r = dividendes(int(nb), prix, dpa, var)
        c = st.columns(4)
        c[0].metric("Montant investi", fcfa(r["investi"]))
        c[1].metric("Dividende brut", fcfa(r["dividende_brut"]))
        c[2].metric("Rendement du dividende", pct(r["rendement"]))
        c[3].metric("Valeur théorique", fcfa(r["valeur"]), f"{var:+d} %")
        st.plotly_chart(charts.barres(["Plus/moins-value", "Dividende brut", "Gain total"],
                                      [r["plus_value"], r["dividende_brut"], r["gain_total"]],
                                      "Décomposition du résultat (avant frais et impôts)", axe_y="FCFA"),
                        width="stretch")
        st.markdown(f"**Pas à pas :** {int(nb)} × {fcfa(prix)} = **{fcfa(r['investi'])}** ; dividende "
                    f"{int(nb)} × {fcfa(dpa)} = **{fcfa(r['dividende_brut'])}** ; rendement = {dpa:g} ÷ {prix:g} "
                    f"= **{pct(r['rendement'])}**.")
    with a:
        ui.parcours_lecons(4)
