"""Module 10 : simulateur de bourse (capital virtuel)."""
import math
import pandas as pd
import streamlit as st

from config import CAPITAL_INITIAL, FRAIS_SIMULATION_DEFAUT, VARIATION_MAX
from utils import charts, content, database as db, ui
from utils.calculations import fcfa, serie_simulee

SEANCES_MAX = 500
PERIODE_REVENU = 60     # un dividende / coupon toutes les 60 séances simulées
PREMIER_REVENU = 10


@st.cache_data
def prix_simules(symbole: str, initial: float, vol: float) -> list[float]:
    return serie_simulee("sim-" + symbole, initial, vol, SEANCES_MAX).tolist()


def etat(transactions: list[dict], jusqu_a: int | None = None) -> dict:
    """Recalcule solde, quantités, coût moyen et gains à partir de l'historique."""
    cash, positions, realise, revenus = float(CAPITAL_INITIAL), {}, 0.0, 0.0
    for t in transactions:
        if jusqu_a is not None and t["jour"] > jusqu_a:
            continue
        p = positions.setdefault(t["symbole"], {"qte": 0, "cout": 0.0})
        brut = t["quantite"] * t["prix"]
        if t["sens"] == "ACHAT":
            cash -= brut + t["frais"]
            p["qte"] += t["quantite"]
            p["cout"] += brut + t["frais"]
        elif t["sens"] == "VENTE":
            if p["qte"] <= 0 or t["quantite"] <= 0 or t["quantite"] > p["qte"]:
                raise ValueError(f"Historique incohérent : vente supérieure à la position {t['symbole']}.")
            moyen = p["cout"] / p["qte"]
            cash += brut - t["frais"]
            realise += brut - t["frais"] - moyen * t["quantite"]
            p["qte"] -= t["quantite"]
            p["cout"] -= moyen * t["quantite"]
        elif t["sens"] == "DIVIDENDE":
            cash += brut
            revenus += brut
        else:
            raise ValueError(f"Type de transaction inconnu : {t['sens']}.")
    return {"cash": cash, "positions": {s: p for s, p in positions.items() if p["qte"] > 0},
            "realise": realise, "revenus": revenus}


def passer_ordre(util: str, jour: int, symbole: str, sens: str, qte: int, prix: float, limite: float | None,
                 taux_frais: float) -> str:
    """Contrôle puis enregistre un ordre virtuel."""
    if sens not in ("ACHAT", "VENTE"):
        raise ValueError("Le sens doit être ACHAT ou VENTE.")
    if isinstance(qte, bool) or not isinstance(qte, int) or qte <= 0:
        raise ValueError("La quantité doit être un entier positif.")
    if isinstance(jour, bool) or not isinstance(jour, int) or not 0 <= jour <= SEANCES_MAX:
        raise ValueError("La séance doit être comprise entre 0 et 500.")
    if not symbole or not isinstance(symbole, str):
        raise ValueError("Le symbole est obligatoire.")
    if not math.isfinite(float(prix)) or prix <= 0:
        raise ValueError("Le cours simulé doit être un montant positif et fini.")
    if not math.isfinite(float(taux_frais)) or not 0 <= taux_frais <= 100:
        raise ValueError("Le taux de frais doit être compris entre 0 et 100 %.")
    if limite is not None and (not math.isfinite(float(limite)) or limite <= 0):
        raise ValueError("Le cours limite doit être un montant positif et fini.")
    if limite is not None and (prix > limite if sens == "ACHAT" else prix < limite):
        raise ValueError(f"Ordre non exécuté : le cours simulé ({fcfa(prix)}) ne respecte pas votre limite.")
    e = etat(db.transactions(util))
    frais = round(qte * prix * taux_frais / 100)
    if sens == "ACHAT" and qte * prix + frais > e["cash"]:
        raise ValueError(f"Solde insuffisant : il faut {fcfa(qte * prix + frais)}, vous avez {fcfa(e['cash'])}.")
    if sens == "VENTE" and qte > e["positions"].get(symbole, {}).get("qte", 0):
        raise ValueError("Vous ne possédez pas assez de titres pour vendre cette quantité.")
    db.ajouter_transaction(util, jour, symbole, sens, qte, prix, frais)
    return f"{sens.capitalize()} virtuel de {qte} {symbole} à {fcfa(prix)} exécuté (frais {fcfa(frais)})."


def avancer(util: str, jour: int, nb: int, societes: pd.DataFrame) -> None:
    """Passe des séances et verse les revenus fictifs aux détenteurs."""
    for j in range(jour + 1, min(jour + nb, SEANCES_MAX) + 1):
        if j % PERIODE_REVENU == PREMIER_REVENU:
            positions = etat(db.transactions(util))["positions"]
            for s in societes.itertuples():
                q = positions.get(s.symbole, {}).get("qte", 0)
                if q and s.dividende > 0:
                    db.ajouter_transaction(util, j, s.symbole, "DIVIDENDE", q, float(s.dividende), 0)
        db.ecrire(util, "sim_jour", j)


def page() -> None:
    ui.entete(10, "s'entraîner à investir sans risquer un seul franc.")
    st.error("🧪 **SIMULATION** : les trajectoires de cours, revenus périodiques et transactions sont simulés. "
             "La colonne `nature` précise si les valeurs de départ sont fictives ou documentées. Aucun cours en "
             "direct n'est utilisé et aucun ordre réel n'est transmis.")
    u = ui.util()
    try:
        societes = content.valider_societes(content.societes())
    except (ValueError, OSError, pd.errors.ParserError) as err:
        st.error(f"Fichier data/societes.csv invalide : {err}")
        return
    try:
        jour = int(db.lire(u, "sim_jour", "0"))
    except (TypeError, ValueError):
        jour = 0
    jour = max(0, min(jour, SEANCES_MAX))
    cours = {s.symbole: prix_simules(s.symbole, float(s.prix_initial), float(s.volatilite))
             for s in societes.itertuples()}
    noms = dict(zip(societes["symbole"], societes["nom"]))
    message = st.session_state.pop("sim_message", None)
    if message:
        st.success(message)

    e = etat(db.transactions(u))
    valeur_titres = sum(p["qte"] * cours.get(s, [0] * (jour + 1))[jour] for s, p in e["positions"].items())
    total = e["cash"] + valeur_titres
    m = [*st.columns(2), *st.columns(2)]     # 2 x 2 : montants lisibles en entier
    m[0].metric("Valeur du portefeuille", fcfa(total), fcfa(total - CAPITAL_INITIAL), border=True)
    m[1].metric("Solde disponible", fcfa(e["cash"]), border=True)
    m[2].metric("Gains réalisés", fcfa(e["realise"]), border=True)
    m[3].metric("Dividendes simulés", fcfa(e["revenus"]), border=True)

    a, b, c, d = st.columns([2, 1, 1, 1])
    a.markdown(f"### 📅 Séance simulée n° {jour}")
    for col, nb in [(b, 1), (c, 5), (d, 20)]:
        col.button(f"⏭️ +{nb} séance{'s' if nb > 1 else ''}", key=f"av{nb}", on_click=avancer,
                   args=(u, jour, nb, societes), disabled=jour >= SEANCES_MAX, width="stretch")

    st.subheader("Liste des valeurs")
    liste = pd.DataFrame([{"Symbole": s.symbole, "Nom": s.nom, "Secteur": s.secteur, "Nature": s.nature,
                           "Cours simulé": cours[s.symbole][jour],
                           "Variation %": round((cours[s.symbole][jour] / cours[s.symbole][jour - 1] - 1) * 100, 2)
                           if jour else 0.0, "Dividende/coupon de référence": s.dividende} for s in societes.itertuples()])
    st.dataframe(liste, hide_index=True, width="stretch")

    st.subheader("Passer un ordre virtuel")
    x, y, z = st.columns(3)
    sym = x.selectbox("Valeur", societes["symbole"], format_func=noms.get)
    sens = y.radio("Sens", ["ACHAT", "VENTE"], horizontal=True)
    qte = z.number_input("Quantité", 1, 1_000_000, 1)
    type_ = x.radio("Type d'ordre", ["Au marché", "À cours limité"], horizontal=True)
    prix = cours[sym][jour]
    limite = y.number_input("Prix limite (FCFA)", 5.0, 1e7, float(prix), step=5.0) if type_ != "Au marché" else None
    frais = z.number_input("Frais (% — hypothèse)", 0.0, 5.0, FRAIS_SIMULATION_DEFAUT, step=0.1)
    cout = qte * prix * (1 + frais / 100 if sens == "ACHAT" else 1 - frais / 100)
    st.caption(f"Cours simulé : {fcfa(prix)} · Montant estimé : {fcfa(cout)} · Vous détenez "
               f"{e['positions'].get(sym, {}).get('qte', 0)} titre(s).")
    if st.button("Valider l'ordre virtuel", type="primary"):
        try:
            st.session_state["sim_message"] = passer_ordre(u, jour, sym, sens, int(qte), prix, limite, frais)
        except ValueError as err:
            st.error(str(err))
        else:
            st.rerun()

    st.subheader("Mon portefeuille")
    if e["positions"]:
        lignes = []
        for s, p in e["positions"].items():
            actuel = cours.get(s, [0] * (jour + 1))[jour]
            lignes.append({"Valeur": noms.get(s, s), "Quantité": p["qte"], "Coût moyen": round(p["cout"] / p["qte"]),
                           "Cours": actuel, "Valeur actuelle": p["qte"] * actuel,
                           "Gain/perte latent": round(p["qte"] * actuel - p["cout"])})
        t = pd.DataFrame(lignes)
        st.dataframe(t, hide_index=True, width="stretch")
        st.plotly_chart(charts.camembert(list(t["Valeur"]) + ["Liquidités"], list(t["Valeur actuelle"]) + [e["cash"]],
                                         "Répartition"), width="stretch")
    else:
        st.info("Aucun titre pour l'instant : passez un premier ordre d'achat.")

    tx = db.transactions(u)
    if jour:
        evolution = []
        for j in range(jour + 1):
            ej = etat(tx, j)
            evolution.append({"séance": j, "Valeur du portefeuille": ej["cash"] + sum(
                p["qte"] * cours.get(s, [0] * (j + 1))[j] for s, p in ej["positions"].items())})
        st.plotly_chart(charts.lignes(pd.DataFrame(evolution), "séance", ["Valeur du portefeuille"],
                                      "Évolution du portefeuille (simulation)", "FCFA"), width="stretch")
    st.subheader("Historique des transactions")
    if tx:
        h = pd.DataFrame(tx)[["jour", "sens", "symbole", "quantite", "prix", "frais"]]
        st.dataframe(h, hide_index=True, width="stretch")
        st.download_button("Télécharger l'historique (CSV)", h.to_csv(index=False, sep=";").encode("utf-8-sig"),
                           "transactions_virtuelles.csv", "text/csv")
    else:
        st.caption("Aucune transaction.")
    with st.expander("♻️ Recommencer la simulation"):
        st.write(f"Efface les transactions et revient à {fcfa(CAPITAL_INITIAL)}.")
        if st.checkbox("Je confirme la remise à zéro") and st.button("Réinitialiser"):
            db.reinitialiser_simulation(u)
            st.session_state["sim_message"] = "Simulation réinitialisée."
            st.rerun()
    st.caption(f"Règles du jeu : variation limitée à ±{VARIATION_MAX:.1%} par séance ; exécution immédiate au cours "
               f"simulé ; revenus fictifs versés toutes les {PERIODE_REVENU} séances (première à la séance "
               f"{PREMIER_REVENU}) ; fiscalité ignorée.")
