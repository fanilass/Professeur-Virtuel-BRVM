"""Progression individuelle, historique et sauvegarde."""
import pandas as pd
import streamlit as st

from config import MODULES
from utils import charts, content, database as db, ui


def page() -> None:
    st.title("📊 Ma progression")
    u = ui.util()
    av = ui.avancement()
    st.progress(av["part_cours"], f"Cours et notions validés : {av['part_cours']:.0%}")
    noms = [f"M{n}" for n in av["detail"]]
    st.plotly_chart(charts.barres(noms, [100 * min(f / max(t, 1), 1) for f, t in av["detail"].values()],
                                  "Avancement par module (%)"), width="stretch")
    st.caption(" · ".join(f"M{n} = {MODULES[n][1]}" for n in av["detail"]))
    notes = [r for r in db.resultats(u) if r["quiz"] == "final" or r["quiz"].startswith("module:")]
    if notes:
        st.subheader("Mes notes")
        st.dataframe(pd.DataFrame(notes)[["date", "quiz", "note"]], hide_index=True, width="stretch")
    st.subheader("Historique d'apprentissage")
    titres = content.titres()
    lignes = [{"Leçon": titres[h["lecon"]][1], "Module": titres[h["lecon"]][0],
               "Consultée le": h["vue_le"][:16].replace("T", " "), "Validée": "✅" if h["terminee"] else "—"}
              for h in db.historique(u) if h["lecon"] in titres]
    if lignes:
        st.dataframe(pd.DataFrame(lignes), hide_index=True, width="stretch")
    else:
        st.info("Vous n'avez encore consulté aucune leçon.")
    st.subheader("💾 Sauvegarder ou restaurer")
    st.caption("En ligne (Streamlit Cloud), la base peut être effacée au redémarrage : téléchargez régulièrement "
               "votre sauvegarde.")
    st.download_button("Télécharger ma sauvegarde", lambda: db.exporter(u), "ma_progression.json",
                       "application/json")
    fichier = st.file_uploader("Restaurer une sauvegarde (remplace la progression actuelle)", ["json"])
    if fichier and st.button("Restaurer"):
        try:
            db.importer(u, fichier.getvalue().decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as err:
            st.error(str(err))
        else:
            st.success("Progression restaurée.")
