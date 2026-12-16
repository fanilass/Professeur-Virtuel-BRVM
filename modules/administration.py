"""Interface administrateur : cours, quiz, exercices, glossaire et données."""
import hmac
import json

import streamlit as st

from config import DOSSIER_DATA, MODULES
from utils import content

NOMS = {"Cours": "cours", "Quiz (banque de questions)": "quiz", "Exercices (cas pratiques)": "exercices",
        "Glossaire": "glossaire"}


def _modele(nom: str, elements: list) -> dict:
    """Gabarit d'un nouvel élément avec un identifiant libre."""
    prefixe = {"cours": "X", "quiz": "B", "exercices": "C", "glossaire": "G"}[nom]
    n = 1
    while any(e["id"] == f"{prefixe}{n:02d}" for e in elements):
        n += 1
    ident = f"{prefixe}{n:02d}"
    q = {"enonce": "", "choix": ["", ""], "reponse": 0, "explication": ""}
    return {
        "cours": {"id": ident, "module": 1, "titre": "", "simple": "", "intermediaire": "", "avance": "",
                  "exemple": "", "image": "", "schema": "", "question": q},
        "glossaire": {"id": ident, "terme": "", "definition": "", "debutant": "", "avance": "", "exemple": "",
                      "image": "", "question": q},
        "quiz": {"id": ident, "module": 1, "type": "qcm", "enonce": "", "choix": ["", ""], "reponse": 0,
                 "valeur": None, "tolerance": 0.01, "unite": "", "explication": ""},
        "exercices": {"id": ident, "titre": "", "situation": "", "valeur": 0, "tolerance": 0.01, "correction": ""},
    }[nom]


def _formulaire(nom: str, e: dict, cle: str) -> dict:
    """Un champ de saisie adapté à chaque propriété."""
    r = {}
    for k, v in e.items():
        kk = f"{cle}_{k}"
        if k == "id":
            r[k] = st.text_input("Identifiant", v, disabled=True, key=kk)
        elif k == "module":
            r[k] = st.selectbox("Module", list(MODULES), list(MODULES).index(v),
                                format_func=lambda n: f"{n}. {MODULES[n][1]}", key=kk)
        elif k == "type":
            types = ["qcm", "vf", "calcul"]
            r[k] = st.selectbox("Type", types, types.index(v) if v in types else 0, key=kk)
        elif k == "question":
            st.markdown("**Question de compréhension**")
            r[k] = _formulaire(nom, v, kk)
        elif k == "choix":
            r[k] = [x.strip() for x in st.text_area("Choix (un par ligne)", "\n".join(v or []), key=kk).splitlines()
                    if x.strip()]
        elif k == "reponse":
            r[k] = int(st.number_input("Numéro de la bonne réponse (1 = premier choix)", 1, 10, (v or 0) + 1,
                                       key=kk)) - 1
        elif k in ("valeur", "tolerance"):
            r[k] = st.number_input(k.capitalize(), value=None if v is None else float(v), format="%.4f", key=kk)
        else:
            r[k] = st.text_area(k.capitalize(), v or "", key=kk, height=80)
    return r


def page() -> None:
    st.title("🔐 Administration")
    try:
        secret = str(st.secrets.get("ADMIN_PASSWORD", ""))
    except (FileNotFoundError, KeyError):
        secret = ""
    if not secret:
        st.warning("Administration désactivée. Définissez `ADMIN_PASSWORD` dans `.streamlit/secrets.toml` "
                   "(en local) ou dans les Secrets de Streamlit Cloud.")
        return
    if not st.session_state.get("admin"):
        with st.form("connexion_admin"):
            saisie = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Se connecter"):
                if hmac.compare_digest(saisie.encode(), secret.encode()):
                    st.session_state["admin"] = True
                    st.rerun()
                st.error("Mot de passe incorrect.")
        return
    st.button("Se déconnecter", on_click=lambda: st.session_state.pop("admin", None))
    st.info("Les modifications sont écrites dans le dossier data/. Sur Streamlit Cloud elles sont temporaires : "
            "téléchargez les fichiers et ajoutez-les à votre dépôt GitHub.")
    message = st.session_state.pop("admin_message", None)
    if message:
        st.success(message)
    a, b, c = st.tabs(["✏️ Contenus", "📥 Valeurs (CSV/Excel)", "💾 Fichiers"])
    with a:
        nom = NOMS[st.selectbox("Type de contenu", list(NOMS))]
        elements = content.charger(nom)
        ids = ["➕ Nouveau"] + [e["id"] for e in elements]
        libelle = {e["id"]: f"{e['id']} — {e.get('titre') or e.get('terme') or e.get('enonce', '')[:60]}"
                   for e in elements}
        choix = st.selectbox("Élément", ids, format_func=lambda i: libelle.get(i, i), key=f"elt_{nom}")
        nouveau = choix == ids[0]
        courant = _modele(nom, elements) if nouveau else next(e for e in elements if e["id"] == choix)
        with st.form(f"edit_{nom}_{courant['id']}"):
            saisi = _formulaire(nom, courant, f"a_{nom}_{courant['id']}")
            if st.form_submit_button("Enregistrer", type="primary"):
                liste = elements + [saisi] if nouveau else [saisi if e["id"] == choix else e for e in elements]
                try:
                    content.enregistrer(nom, liste)
                except (ValueError, OSError) as err:
                    st.error(str(err))
                else:
                    st.session_state["admin_message"] = f"{saisi['id']} enregistré."
                    st.rerun()
        if not nouveau:
            confirme = st.checkbox("Je confirme la suppression", key=f"conf_{nom}_{choix}")
            if st.button("🗑️ Supprimer", disabled=not confirme):
                try:
                    content.enregistrer(nom, [e for e in elements if e["id"] != choix])
                except (ValueError, OSError) as err:
                    st.error(str(err))
                else:
                    st.session_state["admin_message"] = f"{choix} supprimé."
                    st.rerun()
    with b:
        st.markdown("Colonnes attendues : " + ", ".join(f"`{c}`" for c in content.COLONNES_SOCIETES) +
                    ". Indiquez **FICTIF** ou la source et la date dans `nature`.")
        f = st.file_uploader("Nouveau fichier de valeurs du simulateur", ["csv", "xlsx"])
        if f:
            try:
                df = content.valider_societes(content.lire_tableau(f))
            except ValueError as err:
                st.error(str(err))
            else:
                st.dataframe(df, hide_index=True)
                if st.button("Remplacer les valeurs"):
                    try:
                        content.enregistrer_societes(df)
                    except (ValueError, OSError) as err:
                        st.error(f"Impossible d'enregistrer le fichier : {err}")
                    else:
                        st.success("Valeurs remplacées. Les simulations en cours doivent être réinitialisées.")
    with c:
        for nom in content.FICHIERS:
            st.download_button(f"⬇️ {nom}.json", json.dumps(content.charger(nom), ensure_ascii=False, indent=1),
                               f"{nom}.json", "application/json", key=f"dl_{nom}")
        st.download_button("⬇️ societes.csv", (DOSSIER_DATA / "societes.csv").read_bytes(), "societes.csv",
                           "text/csv")
