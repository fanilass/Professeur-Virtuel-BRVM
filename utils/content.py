"""Lecture et écriture des contenus pédagogiques (JSON et CSV)."""
from __future__ import annotations

import json
import math
import os

import numpy as np
import pandas as pd

from config import DOSSIER_DATA, MODULES

FICHIERS = ["cours", "glossaire", "quiz", "exercices"]
COLONNES_SOCIETES = ["symbole", "nom", "secteur", "type", "prix_initial", "dividende", "bpa",
                     "volatilite", "nature"]


def charger(nom: str) -> list[dict]:
    try:
        return json.loads((DOSSIER_DATA / f"{nom}.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        raise RuntimeError(f"Le fichier data/{nom}.json est absent ou mal formé : {err}") from err


def valider(nom: str, elements: list) -> None:
    """Refuse un contenu incomplet avant de l'enregistrer."""
    requis = {
        "cours": ["id", "module", "titre", "simple", "intermediaire", "avance", "exemple", "question"],
        "glossaire": ["id", "terme", "definition", "debutant", "exemple", "question"],
        "quiz": ["id", "module", "type", "enonce", "explication"],
        "exercices": ["id", "titre", "situation", "valeur", "tolerance", "correction"],
    }.get(nom)
    if requis is None:
        raise ValueError(f"Type de contenu inconnu : {nom}")
    if not isinstance(elements, list) or not elements:
        raise ValueError("Le contenu doit être une liste non vide.")
    ids = []
    for e in elements:
        if not isinstance(e, dict):
            raise ValueError("Chaque élément doit être un objet JSON.")
        manquants = [k for k in requis if e.get(k) in (None, "")]
        if manquants:
            raise ValueError(f"Champs manquants : {', '.join(manquants)}")
        if not isinstance(e["id"], str) or not e["id"].strip():
            raise ValueError("Chaque identifiant doit être un texte non vide.")
        ids.append(e["id"])
        if "module" in requis and (not isinstance(e["module"], int) or isinstance(e["module"], bool)
                                    or e["module"] not in MODULES):
            raise ValueError(f"Module inconnu : {e['module']}")
        q = e.get("question") if nom in ("cours", "glossaire") else (e if e.get("type") in ("qcm", "vf") else None)
        if q is not None:
            if not isinstance(q, dict) or not all(isinstance(q.get(k), str) and q[k].strip()
                                                  for k in ("enonce", "explication")) \
                    or not isinstance(q.get("choix"), list) \
                    or len(q.get("choix") or []) < 2 or not all(isinstance(x, str) and x.strip() for x in q["choix"]) \
                    or not isinstance(q.get("reponse"), int) or isinstance(q.get("reponse"), bool) \
                    or not 0 <= q["reponse"] < len(q["choix"]):
                raise ValueError(f"{e['id']} : il faut au moins 2 choix et une réponse valide.")
        if nom == "quiz" and e.get("type") not in ("qcm", "vf", "calcul", "cas"):
            raise ValueError(f"{e['id']} : type de quiz inconnu.")
        if (nom == "quiz" and e.get("type") in ("calcul", "cas")) or nom == "exercices":
            if not isinstance(e.get("valeur"), (int, float)) or isinstance(e.get("valeur"), bool) \
                    or not math.isfinite(e["valeur"]):
                raise ValueError(f"{e['id']} : la réponse numérique est obligatoire.")
            tolerance = e.get("tolerance", 0.01)
            if not isinstance(tolerance, (int, float)) or not math.isfinite(tolerance) or tolerance < 0:
                raise ValueError(f"{e['id']} : la tolérance doit être un nombre positif ou nul.")
        if nom == "quiz":
            tolerance = e.get("tolerance", 0.01)
            if not isinstance(tolerance, (int, float)) or not math.isfinite(tolerance) or tolerance < 0:
                raise ValueError(f"{e['id']} : la tolérance doit être positive ou nulle.")
        if nom == "cours":
            champs_texte = ("titre", "simple", "intermediaire", "avance", "exemple")
            if any(not isinstance(e[k], str) or not e[k].strip() for k in champs_texte):
                raise ValueError(f"{e['id']} : le titre, les explications et l'exemple doivent être renseignés.")
        if nom == "glossaire":
            champs_texte = ("terme", "definition", "debutant", "exemple")
            if any(not isinstance(e[k], str) or not e[k].strip() for k in champs_texte):
                raise ValueError(f"{e['id']} : le terme, la définition et l'exemple doivent être renseignés.")
        if nom == "exercices" and any(not isinstance(e[k], str) or not e[k].strip()
                                       for k in ("titre", "situation", "correction")):
            raise ValueError(f"{e['id']} : le titre, la situation et la correction sont obligatoires.")
        if nom == "quiz" and any(not isinstance(e[k], str) or not e[k].strip()
                                  for k in ("enonce", "explication")):
            raise ValueError(f"{e['id']} : l'énoncé et l'explication sont obligatoires.")
    if len(ids) != len(set(ids)):
        raise ValueError("Identifiants en double.")


def enregistrer(nom: str, elements: list) -> None:
    valider(nom, elements)
    cible = DOSSIER_DATA / f"{nom}.json"
    temporaire = cible.with_suffix(".tmp")
    temporaire.write_text(json.dumps(elements, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(temporaire, cible)       # écriture atomique


def lecons(module: int | None = None) -> list[dict]:
    tout = charger("cours")
    return [c for c in tout if module is None or c["module"] == module]


def titres() -> dict[str, tuple[int, str]]:
    """identifiant -> (module, titre), cours et glossaire confondus."""
    d = {c["id"]: (c["module"], c["titre"]) for c in charger("cours")}
    d.update({g["id"]: (3, g["terme"]) for g in charger("glossaire")})
    return d


def societes() -> pd.DataFrame:
    return pd.read_csv(DOSSIER_DATA / "societes.csv")


def lire_tableau(fichier) -> pd.DataFrame:
    """Lit un CSV (séparateur détecté) ou un classeur Excel déposé par l'utilisateur."""
    try:
        if fichier.name.lower().endswith((".xlsx", ".xlsm")):
            return pd.read_excel(fichier)
        try:
            return pd.read_csv(fichier, sep=None, engine="python", encoding="utf-8-sig")
        except UnicodeDecodeError:
            fichier.seek(0)
            return pd.read_csv(fichier, sep=None, engine="python", encoding="latin-1")
    except Exception as err:
        raise ValueError(f"Fichier illisible : {err}") from err


def valider_societes(df: pd.DataFrame) -> pd.DataFrame:
    manquantes = [c for c in COLONNES_SOCIETES if c not in df.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes : {', '.join(manquantes)}")
    d = df[COLONNES_SOCIETES].copy()
    for c in ["symbole", "nom", "secteur", "type", "nature"]:
        d[c] = d[c].astype("string").str.strip()
    for c in ["prix_initial", "dividende", "bpa", "volatilite"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    numeriques = d[["prix_initial", "dividende", "bpa", "volatilite"]].to_numpy(dtype=float)
    if d.empty or d.isna().any().any() or d[["symbole", "nom", "secteur", "type", "nature"]].eq("").any().any() \
            or not np.isfinite(numeriques).all() or (d["prix_initial"] <= 0).any() \
            or (d[["dividende", "volatilite"]] < 0).any().any() \
            or (d["volatilite"] > 0.075).any() or not d["type"].isin(["Action", "Obligation"]).all() \
            or d["symbole"].str.upper().duplicated().any():
        raise ValueError("Données incomplètes ou invalides : cours positifs, symboles uniques, type Action/Obligation, "
                         "dividende/volatilité non négatifs et volatilité ≤ 7,5 % par séance.")
    d["symbole"] = d["symbole"].str.upper()
    return d


def enregistrer_societes(df: pd.DataFrame) -> None:
    """Valide puis remplace les valeurs du simulateur sans laisser un CSV partiel."""
    d = valider_societes(df)
    cible = DOSSIER_DATA / "societes.csv"
    temporaire = cible.with_suffix(".csv.tmp")
    d.to_csv(temporaire, index=False, encoding="utf-8")
    os.replace(temporaire, cible)
