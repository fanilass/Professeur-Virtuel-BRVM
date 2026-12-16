"""Module 9 : portefeuille et risques."""
import pandas as pd
import streamlit as st

from utils import charts, content, ui
from utils.calculations import analyse_portefeuille, fcfa, pct


def page() -> None:
    ui.entete(9, "répartir son argent et maîtriser le risque.")
    a, b = st.tabs(["📚 Cours", "🧺 Simulateur de portefeuille"])
    with b:
        noms = list(content.societes()["nom"]) + ["Liquidités"]
        st.markdown("Modifiez le tableau (ajoutez ou supprimez des lignes). Les valeurs sont **fictives** ; "
                    "les rendements et variations sont **vos hypothèses**.")
        defaut = pd.DataFrame({"Valeur": [noms[0], noms[1], noms[7]], "Montant": [200_000, 150_000, 150_000],
                               "Rendement %": [6.0, 7.0, 6.0], "Variation cours %": [5.0, -3.0, 0.0]})
        saisie = st.data_editor(defaut, num_rows="dynamic", hide_index=True, width="stretch", key="ptf",
                                column_config={"Valeur": st.column_config.SelectboxColumn(options=noms, required=True),
                                               "Montant": st.column_config.NumberColumn("Montant", min_value=0)})
        try:
            r = analyse_portefeuille(saisie)
        except (ValueError, KeyError) as err:
            st.error(str(err))
        else:
            m = st.columns(4)
            m[0].metric("Capital réparti", fcfa(r["total"]))
            m[1].metric("Rendement hypothétique total", pct(r["rendement"]))
            m[2].metric("Revenus attendus", fcfa(r["revenu"]))
            m[3].metric("Plus/moins-value", fcfa(r["pv"]))
            t = r["table"].groupby("Valeur", as_index=False)["Montant"].sum()
            st.plotly_chart(charts.camembert(t["Valeur"], t["Montant"], "Répartition des investissements"),
                            width="stretch")
            st.dataframe(r["table"].round(1), hide_index=True, width="stretch")
            # concentration calculée par valeur (les doublons sont regroupés)
            poids = t["Montant"] / t["Montant"].sum()
            hhi = float((poids ** 2).sum())
            niveau = "Faible" if hhi < 0.18 else "Modéré" if hhi < 0.30 else "Élevé"
            st.info(f"**Niveau de concentration : {niveau}** — indice de Herfindahl {hhi:.2f}, soit l'équivalent "
                    f"de {1 / hhi:.1f} lignes de même taille. Plus grosse position : {poids.max():.0%}.")
            if poids.max() > 0.4:
                st.warning("Une ligne pèse plus de 40 % : votre résultat dépend fortement d'elle.")
    with a:
        ui.parcours_lecons(9)
