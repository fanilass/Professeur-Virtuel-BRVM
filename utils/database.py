"""Persistance SQLite : profils, progression, résultats et simulation."""
from __future__ import annotations

import hashlib
import json
import math
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS profils(nom TEXT PRIMARY KEY, sel TEXT NOT NULL, empreinte TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS lecons(util TEXT, lecon TEXT, vue_le TEXT, terminee INTEGER DEFAULT 0,
    PRIMARY KEY(util, lecon));
CREATE TABLE IF NOT EXISTS favoris(util TEXT, lecon TEXT, PRIMARY KEY(util, lecon));
CREATE TABLE IF NOT EXISTS resultats(id INTEGER PRIMARY KEY AUTOINCREMENT, util TEXT, quiz TEXT,
    note REAL, detail TEXT, date TEXT);
CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY AUTOINCREMENT, util TEXT, jour INTEGER,
    symbole TEXT, sens TEXT, quantite INTEGER, prix REAL, frais REAL, date TEXT);
CREATE TABLE IF NOT EXISTS reglages(util TEXT, cle TEXT, valeur TEXT, PRIMARY KEY(util, cle));
"""
TABLES_UTIL = ["lecons", "favoris", "resultats", "transactions", "reglages"]


def maintenant() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def connexion():
    con = sqlite3.connect(config.BASE_SQLITE, timeout=15)
    con.row_factory = sqlite3.Row
    try:
        with con:
            yield con
    finally:
        con.close()


def initialiser() -> None:
    config.BASE_SQLITE.parent.mkdir(parents=True, exist_ok=True)
    with connexion() as con:
        con.executescript(SCHEMA)


def requete(sql: str, params: tuple = ()) -> list[dict]:
    with connexion() as con:
        return [dict(r) for r in con.execute(sql, params).fetchall()]


def executer(sql: str, params: tuple = ()) -> None:
    with connexion() as con:
        con.execute(sql, params)


# --- Profils -----------------------------------------------------------------
def _empreinte(code: str, sel: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", code.encode(), bytes.fromhex(sel), 200_000).hex()


def ouvrir_profil(nom: str, code: str) -> str:
    """Crée le profil s'il n'existe pas, sinon vérifie le code. Retourne l'identifiant."""
    nom, code = " ".join(nom.split()), code.strip()
    if not 2 <= len(nom) <= 60 or nom.lower().startswith("invite-"):
        raise ValueError("Le nom doit contenir entre 2 et 60 caractères.")
    if len(code) < 4:
        raise ValueError("Le code doit contenir au moins 4 caractères.")
    lignes = requete("SELECT * FROM profils WHERE nom=?", (nom,))
    if not lignes:
        sel = secrets.token_hex(16)
        executer("INSERT INTO profils VALUES(?,?,?)", (nom, sel, _empreinte(code, sel)))
    elif not secrets.compare_digest(lignes[0]["empreinte"], _empreinte(code, lignes[0]["sel"])):
        raise ValueError("Code incorrect pour ce profil.")
    return nom


def transferer(ancien: str, nouveau: str) -> None:
    """Rattache la progression d'un invité à un profil nommé."""
    with connexion() as con:
        for t in TABLES_UTIL:
            con.execute(f"UPDATE OR IGNORE {t} SET util=? WHERE util=?", (nouveau, ancien))
            con.execute(f"DELETE FROM {t} WHERE util=?", (ancien,))


# --- Cours -------------------------------------------------------------------
def voir_lecon(util: str, lecon: str) -> None:
    executer("""INSERT INTO lecons(util, lecon, vue_le) VALUES(?,?,?)
             ON CONFLICT(util, lecon) DO UPDATE SET vue_le=excluded.vue_le""",
             (util, lecon, datetime.now(timezone.utc).isoformat()))


def terminer_lecon(util: str, lecon: str) -> None:
    voir_lecon(util, lecon)
    executer("UPDATE lecons SET terminee=1 WHERE util=? AND lecon=?", (util, lecon))


def lecons_terminees(util: str) -> set[str]:
    return {r["lecon"] for r in requete("SELECT lecon FROM lecons WHERE util=? AND terminee=1", (util,))}


def historique(util: str, limite: int = 30) -> list[dict]:
    return requete("SELECT lecon, vue_le, terminee FROM lecons WHERE util=? ORDER BY vue_le DESC LIMIT ?",
                   (util, limite))


def favoris(util: str) -> set[str]:
    return {r["lecon"] for r in requete("SELECT lecon FROM favoris WHERE util=?", (util,))}


def basculer_favori(util: str, lecon: str) -> None:
    if lecon in favoris(util):
        executer("DELETE FROM favoris WHERE util=? AND lecon=?", (util, lecon))
    else:
        executer("INSERT INTO favoris VALUES(?,?)", (util, lecon))


# --- Résultats et réglages ---------------------------------------------------
def ajouter_resultat(util: str, quiz: str, note: float, detail: dict | None = None) -> None:
    executer("INSERT INTO resultats(util, quiz, note, detail, date) VALUES(?,?,?,?,?)",
             (util, quiz, note, json.dumps(detail or {}, ensure_ascii=False), maintenant()))


def resultats(util: str, quiz: str | None = None) -> list[dict]:
    if quiz:
        return requete("SELECT * FROM resultats WHERE util=? AND quiz=? ORDER BY id", (util, quiz))
    return requete("SELECT * FROM resultats WHERE util=? ORDER BY id", (util,))


def lire(util: str, cle: str, defaut: str = "") -> str:
    r = requete("SELECT valeur FROM reglages WHERE util=? AND cle=?", (util, cle))
    return r[0]["valeur"] if r else defaut


def ecrire(util: str, cle: str, valeur) -> None:
    executer("""INSERT INTO reglages VALUES(?,?,?)
             ON CONFLICT(util, cle) DO UPDATE SET valeur=excluded.valeur""", (util, cle, str(valeur)))


# --- Simulation --------------------------------------------------------------
def transactions(util: str) -> list[dict]:
    return requete("SELECT * FROM transactions WHERE util=? ORDER BY id", (util,))


def ajouter_transaction(util, jour, symbole, sens, quantite, prix, frais) -> None:
    executer("""INSERT INTO transactions(util, jour, symbole, sens, quantite, prix, frais, date)
             VALUES(?,?,?,?,?,?,?,?)""", (util, jour, symbole, sens, quantite, prix, frais, maintenant()))


def reinitialiser_simulation(util: str) -> None:
    executer("DELETE FROM transactions WHERE util=?", (util,))
    executer("DELETE FROM reglages WHERE util=? AND cle IN ('sim_jour')", (util,))


# --- Sauvegarde / restauration ----------------------------------------------
def exporter(util: str) -> str:
    data = {t: requete(f"SELECT * FROM {t} WHERE util=?", (util,)) for t in TABLES_UTIL}
    return json.dumps({"format": "professeur-bourse-1", "donnees": data}, ensure_ascii=False, indent=1)


def importer(util: str, texte: str) -> None:
    """Remplace la progression de l'utilisateur par celle d'un fichier exporté."""
    try:
        contenu = json.loads(texte)
        if not isinstance(contenu, dict) or contenu.get("format") != "professeur-bourse-1" \
                or not isinstance(contenu.get("donnees"), dict):
            raise ValueError
        donnees = contenu["donnees"]
        inconnues = set(donnees) - set(TABLES_UTIL)
        if inconnues:
            raise ValueError
        attendus = {
            "lecons": {"lecon", "vue_le", "terminee"},
            "favoris": {"lecon"},
            "resultats": {"quiz", "note", "detail", "date"},
            "transactions": {"jour", "symbole", "sens", "quantite", "prix", "frais", "date"},
            "reglages": {"cle", "valeur"},
        }
        for table in TABLES_UTIL:
            lignes = donnees.get(table, [])
            if not isinstance(lignes, list):
                raise ValueError
            for ligne in lignes:
                if not isinstance(ligne, dict) or not attendus[table].issubset(ligne):
                    raise ValueError
                if table in ("lecons", "favoris") and not isinstance(ligne["lecon"], str):
                    raise ValueError
                if table == "lecons" and ligne["terminee"] not in (0, 1, False, True):
                    raise ValueError
                if table == "resultats":
                    if not isinstance(ligne["quiz"], str) or not isinstance(ligne["note"], (int, float)) \
                            or not math.isfinite(ligne["note"]) or not 0 <= ligne["note"] <= 100 \
                            or not isinstance(json.loads(ligne["detail"]), dict):
                        raise ValueError
                if table == "transactions":
                    if ligne["sens"] not in ("ACHAT", "VENTE", "DIVIDENDE") \
                            or not isinstance(ligne["quantite"], int) or ligne["quantite"] <= 0 \
                            or not isinstance(ligne["jour"], int) or not 0 <= ligne["jour"] <= 500 \
                            or not all(math.isfinite(float(ligne[k])) for k in ("prix", "frais")) \
                            or ligne["prix"] <= 0 or ligne["frais"] < 0 or not isinstance(ligne["symbole"], str):
                        raise ValueError
                if table == "reglages" and (not isinstance(ligne["cle"], str)
                                            or not isinstance(ligne["valeur"], str)):
                    raise ValueError
        with connexion() as con:      # tout ou rien
            for t in TABLES_UTIL:
                colonnes = [r["name"] for r in con.execute(f"PRAGMA table_info({t})") if r["name"] != "id"]
                con.execute(f"DELETE FROM {t} WHERE util=?", (util,))
                for ligne in donnees.get(t, []):
                    valeurs = [util if c == "util" else ligne.get(c) for c in colonnes]
                    con.execute(f"INSERT INTO {t}({','.join(colonnes)}) VALUES({','.join('?' * len(colonnes))})",
                                valeurs)
    except (ValueError, KeyError, TypeError, AttributeError, sqlite3.Error, json.JSONDecodeError) as err:
        raise ValueError("Fichier de sauvegarde invalide.") from err
