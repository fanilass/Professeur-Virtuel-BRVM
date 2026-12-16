"""Composants d'interface partagés : utilisateur, progression, cours et quiz."""
from __future__ import annotations

import random
import zlib

import streamlit as st

from config import MODULES
from utils import content, database as db, pdf_generator


def util() -> str:
    return st.session_state["util"]


def niveau() -> str:
    return st.session_state.get("niveau", "Débutant")


def aller(cle: str) -> None:
    """Change de page (les pages sont enregistrées par app.py)."""
    st.switch_page(st.session_state["_pages"][cle])


def entete(numero: int, objectif: str) -> None:
    _, titre, icone = MODULES[numero]
    st.title(f"{icone} Module {numero} : {titre}")
    st.caption(f"🎯 Objectif : {objectif}")


# --- Progression --------------------------------------------------------------
def avancement() -> dict:
    """État d'achèvement de chaque module et pourcentage global."""
    u = util()
    faits = db.lecons_terminees(u)
    ids = {n: [c["id"] for c in content.lecons(n)] for n in MODULES}
    ids[3] = [g["id"] for g in content.charger("glossaire")]
    detail = {n: (len(faits.intersection(l)), len(l)) for n, l in ids.items() if l}
    sens = {t["sens"] for t in db.transactions(u)}
    detail[10] = (len(sens & {"ACHAT", "VENTE"}), 2)
    cas = [c["id"] for c in content.charger("exercices")]
    essayes = {r["quiz"] for r in db.resultats(u)}
    detail[11] = (sum(f"cas:{c}" in essayes for c in cas), len(cas))
    notes = [r["note"] for r in db.resultats(u, "final")]
    detail[12] = (int(bool(notes) and max(notes) >= 70), 1)
    total = sum(t for n, (_, t) in detail.items() if n <= 9)
    fait = sum(f for n, (f, _) in detail.items() if n <= 9)
    return {"detail": dict(sorted(detail.items())), "part_cours": fait / total if total else 0,
            "termines": sum(f >= t for f, t in detail.values()), "meilleure_note": max(notes, default=None)}


# --- Quiz ---------------------------------------------------------------------
def ordre_choix(cle: str, choix: list[str]) -> list[int]:
    """Mélange stable des propositions (Vrai/Faux reste dans l'ordre)."""
    indices = list(range(len(choix)))
    if choix[:2] != ["Vrai", "Faux"]:
        random.Random(zlib.crc32(cle.encode())).shuffle(indices)
    return indices


def quiz_lecon(lecon: dict) -> None:
    q, lid = lecon["question"], lecon["id"]
    st.markdown("#### ✏️ Vérifiez votre compréhension")
    with st.form(f"quiz_{lid}"):
        choix = st.radio(q["enonce"], ordre_choix(lid, q["choix"]), format_func=lambda i: q["choix"][i],
                         index=None, key=f"rep_{lid}")
        valide = st.form_submit_button("Valider ma réponse", type="primary")
    if not valide:
        return
    if choix is None:
        st.warning("Choisissez d'abord une réponse.")
        return
    juste = choix == q["reponse"]
    db.ajouter_resultat(util(), f"lecon:{lid}", 100 if juste else 0)
    if juste:
        db.terminer_lecon(util(), lid)
        st.success(f"✅ Bonne réponse ! {q['explication']} — Leçon validée.")
    else:
        st.error(f"❌ Pas tout à fait. {q['explication']} Relisez puis réessayez.")


def _choisir(cle: str, valeur: str) -> None:
    st.session_state[cle] = valeur


def parcours_lecons(numero: int) -> dict:
    """Affiche le cours d'un module : sommaire, leçon, quiz, favoris et PDF."""
    lecons = content.lecons(numero)
    if not lecons:
        st.info("Aucun cours n'est disponible dans ce module pour le moment.")
        return {}
    ids = [c["id"] for c in lecons]
    par_id = {c["id"]: c for c in lecons}
    faits = db.lecons_terminees(util())
    cle = f"lecon_m{numero}"
    demande = st.session_state.pop("lecon_demandee", None)
    if demande in ids:
        st.session_state[cle] = demande
    elif st.session_state.get(cle) not in ids:      # reprise automatique
        vues = [h["lecon"] for h in db.historique(util(), 500) if h["lecon"] in ids]
        st.session_state[cle] = vues[0] if vues else ids[0]
    else:
        st.session_state[cle] = st.session_state[cle]   # conserve le choix entre deux pages

    st.progress(len(faits.intersection(ids)) / len(ids),
                f"{len(faits.intersection(ids))} leçon(s) validée(s) sur {len(ids)}")
    lid = st.selectbox("Choisissez une leçon", ids, key=cle,
                       format_func=lambda i: f"{'✅' if i in faits else '⬜'} {ids.index(i) + 1}. {par_id[i]['titre']}")
    c = par_id[lid]
    db.voir_lecon(util(), lid)

    with st.container(border=True):
        st.subheader(c["titre"])
        st.markdown(c["simple"])
        if niveau() != "Débutant":
            st.markdown("##### 🔍 Pour approfondir")
            st.markdown(c["intermediaire"])
        if niveau() == "Avancé":
            st.markdown("##### 🎓 Niveau avancé")
            st.markdown(c["avance"])
        a, b = st.columns(2)
        a.info(f"**Exemple chiffré**\n\n{c['exemple']}")
        b.success(f"**Image à retenir**\n\n{c.get('image') or '💡'}")
        if c.get("schema"):
            st.graphviz_chart(c["schema"].replace(
                "digraph{", 'digraph{bgcolor="transparent"; node[shape=box style="rounded,filled" '
                'fillcolor="#E3EFF9" color="#0B4F8A" fontcolor="#102A43"]; edge[color="#12875A"]; '))

    quiz_lecon(c)

    i = ids.index(lid)
    a, b, d, e = st.columns(4)
    a.button("⬅️ Précédente", disabled=i == 0, on_click=_choisir, args=(cle, ids[max(i - 1, 0)]),
             key=f"prec{numero}", width="stretch")
    b.button("Suivante ➡️", disabled=i == len(ids) - 1, on_click=_choisir,
             args=(cle, ids[min(i + 1, len(ids) - 1)]), key=f"suiv{numero}", width="stretch")
    favori = lid in db.favoris(util())
    d.button("★ Retirer des favoris" if favori else "☆ Ajouter aux favoris", on_click=db.basculer_favori,
             args=(util(), lid), key=f"fav{numero}", width="stretch")
    e.download_button("📄 Leçon en PDF", lambda: pdf_generator.cours_pdf(c["titre"], [c]),
                      f"lecon_{lid}.pdf", "application/pdf", key=f"pdf{numero}", width="stretch")
    return c
