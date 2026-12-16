"""Module 7 : analyse fondamentale et technique."""
import numpy as np
import pandas as pd
import streamlit as st

from utils import charts, content, ui
from utils.calculations import fcfa, indicateurs_techniques, pct, serie_simulee, tendance


def _serie_demo(symbole: str, prix: float, vol: float) -> pd.DataFrame:
    cours = serie_simulee(symbole, prix, vol, 179)
    volume = np.random.default_rng(len(symbole)).integers(50, 3000, 180)
    return pd.DataFrame({"date": pd.bdate_range("2026-01-05", periods=180), "cours": cours, "volume": volume})


def _importer() -> pd.DataFrame | None:
    fichier = st.file_uploader("Fichier CSV ou Excel (date, cours, volume facultatif)", ["csv", "xlsx"])
    if not fichier:
        st.info("Déposez par exemple un historique extrait des Bulletins Officiels de la Cote.")
        return None
    try:
        brut = content.lire_tableau(fichier)
        cols = [str(c) for c in brut.columns]
        if brut.empty or not cols:
            raise ValueError("Le fichier est vide ou ne contient aucune colonne.")
        brut.columns = cols

        def devine(*mots, defaut=0):
            return next((i for i, c in enumerate(cols) if any(m in c.lower() for m in mots)), defaut)

        a, b, c, d = st.columns(4)
        cdate = a.selectbox("Colonne date", cols, devine("date"))
        ccours = b.selectbox("Colonne cours", cols, devine("clot", "clôt", "cours", "close", defaut=len(cols) - 1))
        cvol = c.selectbox("Colonne volume", ["(aucune)"] + cols, devine("volume", defaut=-1) + 1)
        csym = d.selectbox("Colonne symbole", ["(aucune)"] + cols, devine("symb", "ticker", "code", defaut=-1) + 1)
        if csym != "(aucune)":
            valeur = st.selectbox("Valeur", sorted(brut[csym].dropna().astype(str).unique()))
            brut = brut[brut[csym].astype(str) == valeur]
        dates = brut[cdate]
        if not pd.api.types.is_datetime64_any_dtype(dates):
            iso = dates.astype(str).str.match(r"^\d{4}-").all()
            dates = pd.to_datetime(dates, errors="coerce", dayfirst=not iso,
                                   format="ISO8601" if iso else "mixed")

        def nombre(s):
            if pd.api.types.is_numeric_dtype(s):
                return s
            return pd.to_numeric(s.astype(str).str.replace(r"\s", "", regex=True).str.replace(",", "."),
                                 errors="coerce")

        d_ = pd.DataFrame({"date": dates, "cours": nombre(brut[ccours])})
        if cvol != "(aucune)":
            d_["volume"] = nombre(brut[cvol])
            if d_["volume"].isna().any() or not np.isfinite(d_["volume"].to_numpy(float)).all() \
                    or (d_["volume"] < 0).any():
                raise ValueError("La colonne volume doit contenir uniquement des nombres positifs ou nuls.")
        d_ = d_.dropna(subset=["date", "cours"])
        if not np.isfinite(d_["cours"].to_numpy(float)).all():
            raise ValueError("La colonne cours contient une valeur non finie.")
        d_ = d_[d_["cours"] > 0].drop_duplicates("date", keep="last")
        if len(d_) < 2:
            raise ValueError("Moins de deux lignes exploitables : vérifiez les colonnes choisies.")
        return d_
    except (ValueError, KeyError, TypeError) as err:
        st.error(f"Import impossible : {err}")
        return None


def page() -> None:
    ui.entete(7, "apprendre à lire les comptes et les graphiques avec esprit critique.")
    a, b, c = st.tabs(["📚 Cours", "🏦 Analyse fondamentale", "📈 Analyse technique"])
    with b:
        st.caption("Exercice avec vos chiffres (les valeurs par défaut sont fictives). Montants en millions de FCFA.")
        x, y, z = st.columns(3)
        ca = x.number_input("Chiffre d'affaires", 1.0, 1e9, 50_000.0)
        rn = y.number_input("Résultat net", -1e9, 1e9, 6_000.0)
        fp = z.number_input("Capitaux propres", 1.0, 1e9, 30_000.0)
        dette = x.number_input("Dettes financières", 0.0, 1e9, 9_000.0)
        nb = y.number_input("Nombre d'actions (millions)", 0.001, 1e6, 10.0)
        cours = z.number_input("Cours (FCFA)", 1.0, 1e8, 7_200.0)
        div = x.number_input("Dividende par action (FCFA)", 0.0, 1e7, 360.0)
        ancien = y.number_input("Chiffre d'affaires N-1", 1.0, 1e9, 46_000.0)
        bpa = rn / nb
        m = st.columns(4)
        m[0].metric("Marge nette", pct(rn / ca * 100))
        m[1].metric("Rentabilité (ROE)", pct(rn / fp * 100))
        m[2].metric("Dettes / capitaux propres", f"{dette / fp:.2f}")
        m[3].metric("Croissance du CA", pct((ca / ancien - 1) * 100))
        m = st.columns(4)
        m[0].metric("BPA", fcfa(bpa))
        m[1].metric("PER", f"{cours / bpa:.1f}" if bpa > 0 else "Non pertinent")
        m[2].metric("Rendement", pct(div / cours * 100))
        m[3].metric("Payout", pct(div / bpa * 100) if bpa > 0 else "Non pertinent")
        for alerte, condition in [("Perte : le PER n'a pas de sens.", rn <= 0),
                                  ("Le dividende dépasse le bénéfice : pérennité à vérifier.", 0 < bpa < div),
                                  ("Endettement élevé (à interpréter selon le secteur ; non valable pour une banque).",
                                   dette / fp > 1)]:
            if condition:
                st.warning(alerte)
    with c:
        source = st.radio("Source des données", ["Série de démonstration (FICTIVE)", "Importer mes données réelles"],
                          horizontal=True)
        if source.startswith("Série"):
            s = content.societes().query("type == 'Action'")
            sym = st.selectbox("Valeur fictive", s["symbole"], format_func=dict(zip(s["symbole"], s["nom"])).get)
            ligne = s.set_index("symbole").loc[sym]
            df, titre = _serie_demo(sym, ligne["prix_initial"], ligne["volatilite"]), "DONNÉES FICTIVES – " + ligne["nom"]
        else:
            df = _importer()
            titre = "Données importées par l'utilisateur"
        if df is not None:
            x, y, z = st.columns(3)
            courte = x.number_input("Moyenne mobile courte", 2, 100, 20)
            longue = y.number_input("Moyenne mobile longue", 3, 300, 50)
            fen = z.number_input("Fenêtre support/résistance", 5, 250, 30)
            if courte >= longue:
                st.error("La moyenne courte doit être plus petite que la longue.")
            else:
                d = indicateurs_techniques(df, int(courte), int(longue), int(fen))
                st.plotly_chart(charts.technique(d, int(courte), int(longue), titre), width="stretch")
                st.markdown(f"**Tendance sur la période récente ({min(60, len(d))} séances) :** "
                            f"{tendance(d['cours'].tail(60))} · Support ≈ {fcfa(d['support'].iloc[-1])} · "
                            f"Résistance ≈ {fcfa(d['resistance'].iloc[-1])} · Dernière date : "
                            f"{d['date'].iloc[-1]:%d/%m/%Y}")
                st.caption("Ces indicateurs décrivent le passé ; ils ne prédisent pas l'avenir. Pensez à ajuster "
                           "les fractionnements avant analyse.")
    with a:
        ui.parcours_lecons(7)
        with st.container(border=True):
            st.markdown("**📌 Cas réel daté – Sonatel (SNTS)** : le BOC du 19/10/2026 indique une clôture à "
                        "42 800 FCFA. Avec un fractionnement de 10 pour 1 entré en vigueur le 26/10, l'équivalent "
                        "mécanique est 4 280 FCFA, hors variation du marché. Une série non ajustée peut donner "
                        "l'impression trompeuse d'une baisse de 90 %. Sources : "
                        "[BOC BRVM du 19/10/2026](https://www.brvm.org/sites/default/files/boc_20261019_2.pdf#page=3) · "
                        "[Avis officiel de fractionnement](https://www.brvm.org/sites/default/files/20261012_-_avis_ndeg304_brvmdg_-_fractionnement_de_laction_sonatel_sn_0.pdf).")
