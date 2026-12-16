"""Recherche de cours, favoris, calculatrices et fiches à télécharger."""
import streamlit as st

from config import MODULES
from utils import content, database as db, pdf_generator, ui
from utils.calculations import fcfa, pct
from utils.tutor import normaliser


def _ouvrir(lid: str, module: int) -> None:
    st.session_state["lecon_demandee"] = lid
    st.session_state["_aller"] = MODULES[module][0]


def page() -> None:
    st.title("🧰 Recherche, favoris et outils")
    titres = content.titres()
    a, b, c, d = st.tabs(["🔎 Rechercher un cours", "★ Favoris", "🧮 Calculatrices", "📄 Fiches et PDF"])
    with a:
        q = normaliser(st.text_input("Mot-clé (puis Entrée)", placeholder="ex. ordre, PER, dividende").strip())
        textes = {x["id"]: normaliser(" ".join(str(v) for v in x.values()))
                  for x in content.charger("cours") + content.charger("glossaire")}
        trouves = [i for i, t in textes.items() if q and q in t]
        if q and not trouves:
            st.warning("Aucun cours trouvé.")
        for lid in trouves[:25]:
            m, titre = titres[lid]
            st.button(f"{MODULES[m][2]} {titre} — module {m}", key=f"r_{lid}", on_click=_ouvrir, args=(lid, m),
                      width="stretch")
    with b:
        favs = [f for f in sorted(db.favoris(ui.util())) if f in titres]
        if not favs:
            st.info("Ajoutez des leçons en favoris avec le bouton ☆ au bas d'une leçon.")
        for lid in favs:
            m, titre = titres[lid]
            x, y = st.columns([5, 1])
            x.button(f"{titre} — module {m}", key=f"f_{lid}", on_click=_ouvrir, args=(lid, m), width="stretch")
            y.button("Retirer", key=f"x_{lid}", on_click=db.basculer_favori, args=(ui.util(), lid))
    with c:
        calc = st.selectbox("Calculatrice", ["Intérêts composés (épargne régulière)", "Seuil de rentabilité avec frais",
                                             "Rendement annualisé"])
        if calc.startswith("Intérêts"):
            x, y = st.columns(2)
            depart = x.number_input("Capital de départ (FCFA)", 0.0, 1e10, 100_000.0)
            mensuel = y.number_input("Versement mensuel (FCFA)", 0.0, 1e9, 25_000.0)
            taux = x.number_input("Taux annuel supposé (%)", -20.0, 30.0, 6.0)
            annees = y.number_input("Années", 1, 40, 5)
            tm, n = (1 + taux / 100) ** (1 / 12) - 1, int(annees) * 12
            final = depart * (1 + tm) ** n + (mensuel * ((1 + tm) ** n - 1) / tm if tm else mensuel * n)
            st.metric("Capital final estimé (hypothèse, non garanti)", fcfa(final))
            st.caption(f"Total versé : {fcfa(depart + mensuel * n)}")
        elif calc.startswith("Seuil"):
            prix = st.number_input("Prix d'achat (FCFA)", 1.0, 1e8, 5000.0)
            frais = st.number_input("Frais à l'achat et à la vente (% chacun)", 0.0, 10.0, 1.5)
            st.metric("Prix de vente minimal pour ne rien perdre", fcfa(prix * (1 + frais / 100) / (1 - frais / 100)))
        else:
            x, y, z = st.columns(3)
            vi = x.number_input("Valeur initiale", 1.0, 1e12, 500_000.0)
            vf = y.number_input("Valeur finale", 0.0, 1e12, 700_000.0)
            an = z.number_input("Durée (années)", 0.25, 60.0, 3.0)
            st.metric("Rendement annualisé", pct(((vf / vi) ** (1 / an) - 1) * 100))
    with d:
        m = st.selectbox("Module", sorted({x["module"] for x in content.lecons()}),
                         format_func=lambda n: f"{n}. {MODULES[n][1]}")
        lecons = content.lecons(m)
        x, y = st.columns(2)
        x.download_button("📘 Support de cours (PDF)",
                          lambda: pdf_generator.cours_pdf(f"Module {m} : {MODULES[m][1]}", lecons),
                          f"cours_module_{m}.pdf", "application/pdf")
        y.download_button("🗒️ Fiche de révision (PDF)",
                          lambda: pdf_generator.revision_pdf(f"Révision : {MODULES[m][1]}", lecons),
                          f"revision_module_{m}.pdf", "application/pdf")
        st.download_button("📖 Glossaire (PDF)",
                           lambda: pdf_generator.glossaire_pdf(content.charger("glossaire")),
                           "glossaire.pdf", "application/pdf")
    cible = st.session_state.pop("_aller", None)
    if cible:
        ui.aller(cible)
