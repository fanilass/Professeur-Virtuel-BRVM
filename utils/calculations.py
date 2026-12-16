"""Calculs financiers purs (sans interface), faciles à tester."""
from __future__ import annotations

import zlib

import numpy as np
import pandas as pd

from config import VARIATION_MAX


def fcfa(x: float) -> str:
    """Formate un montant en FCFA avec séparateur de milliers."""
    return f"{x:,.0f}".replace(",", " ") + " FCFA"


def pct(x: float, dec: int = 2) -> str:
    return f"{x:.{dec}f}".replace(".", ",") + " %"


def dividendes(nb: int, prix_achat: float, dpa: float, variation_pct: float = 0.0) -> dict:
    """Montant investi, dividende brut, rendement et valeur théorique."""
    if not all(np.isfinite(x) for x in (prix_achat, dpa, variation_pct)) or nb <= 0 or prix_achat <= 0 or dpa < 0 or variation_pct < -100:
        raise ValueError("Quantité et prix doivent être positifs ; variation ≥ -100 %.")
    investi = nb * prix_achat
    brut = nb * dpa
    valeur = investi * (1 + variation_pct / 100)
    return {"investi": investi, "dividende_brut": brut, "rendement": dpa / prix_achat * 100,
            "valeur": valeur, "plus_value": valeur - investi,
            "gain_total": valeur - investi + brut}


def echeancier_obligation(montant: float, taux_pct: float, annees: int, frequence: int,
                          amortissable: bool = False) -> pd.DataFrame:
    """Échéancier d'un placement obligataire (coupons et remboursement du capital)."""
    if not all(np.isfinite(x) for x in (montant, taux_pct)) or montant <= 0 or taux_pct < 0 or annees <= 0 or frequence not in (1, 2, 4):
        raise ValueError("Paramètres obligataires invalides.")
    n = annees * frequence
    restant = float(montant)
    lignes = []
    for k in range(1, n + 1):
        interet = restant * taux_pct / 100 / frequence
        capital = montant / n if amortissable else (montant if k == n else 0.0)
        lignes.append({"Échéance": k, "Année": k / frequence, "Capital restant dû": restant,
                       "Intérêt": interet, "Remboursement": capital, "Flux total": interet + capital})
        restant -= capital
    return pd.DataFrame(lignes)


def rendement_actuariel(prix: float, flux: list[float], frequence: int) -> float:
    """Taux annuel effectif (%) qui égalise le prix et les flux (dichotomie)."""
    if not np.isfinite(prix) or prix <= 0 or not flux or frequence not in (1, 2, 4) \
            or not all(np.isfinite(f) and f >= 0 for f in flux) or sum(flux) <= 0:
        raise ValueError("Prix et flux doivent être positifs.")
    bas, haut = -0.99, 1.0

    def valeur(taux):
        return sum(f / (1 + taux) ** ((k + 1) / frequence) for k, f in enumerate(flux))

    for _ in range(60):
        if valeur(bas) >= prix:
            break
        bas = (bas - 1) / 2
    else:
        raise ValueError("Impossible d'encadrer le rendement avec les flux fournis.")
    while valeur(haut) > prix and haut < 1e12:
        haut = haut * 2 + 1
    if valeur(haut) > prix:
        raise ValueError("Impossible d'encadrer le rendement avec les flux fournis.")
    for _ in range(200):
        milieu = (bas + haut) / 2
        va = valeur(milieu)
        bas, haut = (milieu, haut) if va > prix else (bas, milieu)
    return milieu * 100


def analyse_portefeuille(df: pd.DataFrame) -> dict:
    """Poids, revenus, plus-values et concentration (indice de Herfindahl)."""
    d = df.dropna(subset=["Valeur", "Montant"]).copy()
    for col in ["Montant", "Rendement %", "Variation cours %"]:
        d[col] = pd.to_numeric(d[col], errors="coerce").fillna(0.0)
    if not np.isfinite(d[["Montant", "Rendement %", "Variation cours %"]].to_numpy()).all():
        raise ValueError("Les montants, rendements et variations doivent être des nombres finis.")
    if d.empty or (d["Montant"] < 0).any() or d["Montant"].sum() <= 0:
        raise ValueError("Saisissez au moins une ligne avec un montant positif (aucun montant négatif).")
    if (d["Variation cours %"] < -100).any():
        raise ValueError("Une variation ne peut pas être inférieure à -100 %.")
    total = d["Montant"].sum()
    d["Poids %"] = d["Montant"] / total * 100
    d["Revenu"] = d["Montant"] * d["Rendement %"] / 100
    d["Plus/moins-value"] = d["Montant"] * d["Variation cours %"] / 100
    hhi = float(((d["Poids %"] / 100) ** 2).sum())
    gain = d["Revenu"].sum() + d["Plus/moins-value"].sum()
    niveau = "Faible" if hhi < 0.18 else "Modéré" if hhi < 0.30 else "Élevé"
    return {"table": d, "total": total, "revenu": d["Revenu"].sum(),
            "pv": d["Plus/moins-value"].sum(), "rendement": gain / total * 100,
            "hhi": hhi, "nb_effectif": 1 / hhi, "concentration": niveau,
            "poids_max": d["Poids %"].max()}


def serie_simulee(graine: str, prix_initial: float, volatilite: float, jours: int) -> np.ndarray:
    """Marche aléatoire FICTIVE et reproductible, bornée à ±VARIATION_MAX par séance."""
    if not np.isfinite(prix_initial) or prix_initial <= 0 or not np.isfinite(volatilite) \
            or volatilite < 0 or int(jours) < 0:
        raise ValueError("Le prix doit être positif; la volatilité et la durée ne peuvent pas être négatives.")
    rng = np.random.default_rng(zlib.crc32(graine.encode()))
    rendements = np.clip(rng.normal(0.0004, volatilite, jours), -VARIATION_MAX, VARIATION_MAX)
    prix = prix_initial * np.cumprod(np.concatenate([[1.0], 1 + rendements]))
    return np.maximum(np.round(prix / 5) * 5, 5)   # pas de cotation simplifié de 5 FCFA


def indicateurs_techniques(df: pd.DataFrame, courte: int, longue: int, fenetre: int) -> pd.DataFrame:
    """Ajoute moyennes mobiles, support et résistance à une série de cours."""
    d = df.sort_values("date").reset_index(drop=True).copy()
    d[f"MM{courte}"] = d["cours"].rolling(courte).mean()
    d[f"MM{longue}"] = d["cours"].rolling(longue).mean()
    d["support"] = d["cours"].rolling(fenetre, min_periods=1).min()
    d["resistance"] = d["cours"].rolling(fenetre, min_periods=1).max()
    return d


def tendance(cours: pd.Series) -> str:
    """Tendance simple à partir de la pente d'une régression linéaire."""
    if len(cours) < 2 or not np.isfinite(cours.to_numpy(float)).all() or cours.mean() <= 0:
        return "Indéterminée"
    pente = np.polyfit(np.arange(len(cours)), cours.to_numpy(float), 1)[0]
    variation = pente * len(cours) / cours.mean() * 100
    return "Haussière" if variation > 3 else "Baissière" if variation < -3 else "Latérale"


def maitrise(note: float) -> str:
    if note >= 85:
        return "Excellente maîtrise"
    if note >= 70:
        return "Bonne maîtrise"
    if note >= 50:
        return "Maîtrise en progression"
    return "Notions à consolider"
