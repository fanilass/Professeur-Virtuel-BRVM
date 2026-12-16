"""Module 5 : obligations et simulateur."""
import streamlit as st

from utils import charts, ui
from utils.calculations import echeancier_obligation, fcfa, pct, rendement_actuariel

FREQUENCES = {"Annuelle": 1, "Semestrielle": 2, "Trimestrielle": 4}


def page() -> None:
    ui.entete(5, "comprendre le prêt obligataire, ses revenus et ses risques.")
    a, b = st.tabs(["📚 Cours", "🧮 Simulateur obligataire"])
    with b:
        c1, c2 = st.columns(2)
        montant = c1.number_input("Montant investi (FCFA)", 1000.0, 1e10, 1_000_000.0, step=10_000.0)
        taux = c2.number_input("Taux du coupon (% par an)", 0.0, 30.0, 6.0, step=0.1)
        duree = c1.slider("Durée (années)", 1, 20, 5)
        freq = c2.selectbox("Fréquence de paiement", list(FREQUENCES))
        mode = st.radio("Remboursement du capital", ["In fine (à la fin)", "Amortissable (par tranches)"],
                        horizontal=True)
        t = echeancier_obligation(montant, taux, duree, FREQUENCES[freq], mode.startswith("Amortissable"))
        c = st.columns(3)
        c[0].metric("Intérêts estimés", fcfa(t["Intérêt"].sum()))
        c[1].metric("Total des remboursements", fcfa(t["Flux total"].sum()))
        c[2].metric("Rendement actuariel (acheté au nominal)",
                    pct(rendement_actuariel(montant, list(t["Flux total"]), FREQUENCES[freq])))
        st.plotly_chart(charts.barres(t["Échéance"], t["Flux total"], "Flux reçus à chaque échéance", axe_y="FCFA"),
                        width="stretch")
        st.dataframe(t.round(0), hide_index=True, width="stretch")
        st.caption("Hypothèses : acquisition au nominal, aucun défaut, hors frais et fiscalité.")
    with a:
        ui.parcours_lecons(5)
