"""Module 8 : indices et indicateurs de la BRVM."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import BLEU
from utils import charts, ui
from utils.calculations import serie_simulee

# Niveaux PONCTUELS réels du BRVM Composite, avec leur source (pas une série continue).
REPERES = pd.DataFrame(
    [("2023-01-02", 206.34, "BRVM, communiqué du 02/01/2023"), ("2026-03-06", 411.44, "allAfrica"),
     ("2026-07-30", 481.48, "BOC BRVM du 30/07/2026"), ("2026-11-12", 518.96, "BOC BRVM n°216"),
     ("2026-11-26", 453.57, "BOC BRVM n°226"), ("2026-11-30", 456.03, "BOC BRVM n°228"),
     ("2026-12-11", 483.06, "BOC BRVM n°237")], columns=["date", "points", "source"])


def page() -> None:
    ui.entete(8, "lire les indices, la capitalisation et l'activité du marché.")
    a, b, c = st.tabs(["📚 Cours", "📍 Repères réels datés", "🧪 Laboratoire (fictif)"])
    with b:
        fig = go.Figure(go.Scatter(x=REPERES["date"], y=REPERES["points"], mode="markers+text",
                                   text=[f"{v:.0f}" for v in REPERES["points"]], textposition="top center",
                                   marker=dict(size=11, color=BLEU), hovertext=REPERES["source"]))
        fig.update_layout(title="BRVM Composite : quelques niveaux publiés (points non reliés)", height=380,
                          yaxis_title="points")
        st.plotly_chart(fig, width="stretch")
        st.dataframe(REPERES, hide_index=True, width="stretch")
        st.caption("Relevé effectué le 14/12/2026. Ces points ne montrent pas ce qui s'est passé entre deux dates. "
                   "Pour la valeur du jour, consultez www.brvm.org.")
    with c:
        st.warning("DONNÉES FICTIVES : uniquement pour comprendre le calcul d'un indice.")
        noms = ["Société A", "Société B", "Société C"]
        cols = st.columns(3)
        capis = [cols[i].number_input(f"Capitalisation de {n} (milliards)", 1, 10_000, v)
                 for i, (n, v) in enumerate(zip(noms, [600, 300, 100]))]
        variations = [cols[i].slider(f"Variation de {n} (%)", -7.5, 7.5, v, 0.5, key=f"var{i}")
                      for i, (n, v) in enumerate(zip(noms, [-2.0, 4.0, 7.5]))]
        total = sum(capis)
        indice = sum(k * v for k, v in zip(capis, variations)) / total
        x, y = st.columns(2)
        x.metric("Indice pondéré par la capitalisation", f"{indice:+.2f} %")
        y.metric("Moyenne simple (pour comparer)", f"{sum(variations) / 3:+.2f} %")
        st.plotly_chart(charts.camembert(noms, capis, "Poids de chaque société dans l'indice"), width="stretch")
        d = pd.DataFrame({"séance": range(121), "Indice fictif X": serie_simulee("IDX-X", 100, .007, 120),
                          "Indice fictif Y": serie_simulee("IDX-Y", 100, .012, 120)})
        st.plotly_chart(charts.lignes(d, "séance", ["Indice fictif X", "Indice fictif Y"],
                                      "Évolution comparée en base 100 (FICTIF)"), width="stretch")
    with a:
        ui.parcours_lecons(8)
