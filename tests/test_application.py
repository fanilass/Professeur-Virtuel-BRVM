"""Tests : python -m pytest -q  (utilisent une base temporaire)."""
import shutil
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

import config  # noqa: E402
from modules import quiz, simulateur  # noqa: E402
from utils import calculations as calc, content, database as db, pdf_generator, tutor  # noqa: E402

PAGES = ["accueil", "professeur", "progression", "outils", "administration", "decouverte_bourse", "brvm",
         "vocabulaire", "actions_dividendes", "obligations", "investir", "analyse_financiere", "indices",
         "portefeuille", "simulateur", "cas_pratiques", "quiz"]


@pytest.fixture(autouse=True)
def base_temporaire(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "BASE_SQLITE", tmp_path / "test.db")
    data = tmp_path / "data"
    shutil.copytree(RACINE / "data", data, ignore=shutil.ignore_patterns("*.db"))
    monkeypatch.setattr(content, "DOSSIER_DATA", data)
    db.initialiser()


def _script(nom):
    import importlib

    import streamlit as st

    st.session_state.setdefault("util", "invite-test")
    st.session_state.setdefault("niveau", "Avancé")
    st.session_state.setdefault("_pages", {})
    importlib.import_module(f"modules.{nom}").page()


def page(nom):
    at = AppTest.from_function(_script, args=(nom,), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def bouton(at, debut):
    return next(b for b in at.button if debut in b.label)


def ok(at):
    assert not at.exception, [e.value for e in at.exception]
    return at


def test_application_demarre():
    ok(AppTest.from_file(str(RACINE / "app.py"), default_timeout=60).run())


@pytest.mark.parametrize("nom", PAGES)
def test_chaque_page(nom):
    at = page(nom)
    assert at.title or at.header


@pytest.mark.parametrize("numero,nom", [(1, "decouverte_bourse"), (2, "brvm"), (4, "actions_dividendes"),
                                        (5, "obligations"), (6, "investir"), (7, "analyse_financiere"),
                                        (8, "indices"), (9, "portefeuille")])
def test_toutes_les_lecons(numero, nom):
    at = page(nom)
    for c in content.lecons(numero):
        at.selectbox(key=f"lecon_m{numero}").set_value(c["id"]).run()
        ok(at)
        at.radio(key=f"rep_{c['id']}").set_value(c["question"]["reponse"])
        ok(bouton(at, "Valider ma réponse").click().run())
        assert at.success
    assert {c["id"] for c in content.lecons(numero)} <= db.lecons_terminees("invite-test")


def test_favori_et_navigation():
    at = page("decouverte_bourse")
    ok(bouton(at, "Suivante").click().run())
    ok(bouton(at, "Précédente").click().run())
    ok(bouton(at, "☆").click().run())
    assert db.favoris("invite-test") == {"M1L01"}
    ok(page("outils"))


def test_vocabulaire_complet():
    at = page("vocabulaire")
    for g in content.charger("glossaire"):
        ok(at.selectbox(key="terme").set_value(g["id"]).run())
    ok(bouton(at, "Notion suivante").click().run())
    ok(at.text_input[0].set_value("dividende").run())


def test_simulateur():
    at = page("simulateur")
    bouton(at, "Valider l'ordre").click().run()
    ok(at)
    assert len(db.transactions("invite-test")) == 1
    for n in (1, 5, 20):
        ok(at.button(key=f"av{n}").click().run())
    next(r for r in at.radio if r.label == "Sens").set_value("VENTE")
    ok(bouton(at, "Valider l'ordre").click().run())
    assert [t["sens"] for t in db.transactions("invite-test")][-1] == "VENTE"
    ok(at.checkbox[0].check().run())
    ok(bouton(at, "Réinitialiser").click().run())
    assert db.transactions("invite-test") == []


def test_regles_des_ordres():
    u = "x"
    simulateur.passer_ordre(u, 0, "A", "ACHAT", 10, 1000, None, 1)
    with pytest.raises(ValueError):
        simulateur.passer_ordre(u, 0, "A", "VENTE", 11, 1000, None, 1)
    with pytest.raises(ValueError):
        simulateur.passer_ordre(u, 0, "A", "ACHAT", 10_000, 1000, None, 1)
    with pytest.raises(ValueError):
        simulateur.passer_ordre(u, 0, "A", "ACHAT", 1, 1000, 900, 1)
    simulateur.passer_ordre(u, 0, "A", "VENTE", 10, 1100, None, 1)
    e = simulateur.etat(db.transactions(u))
    assert e["cash"] == 1_000_000 - 10_100 + 10_890 and e["realise"] == 790 and not e["positions"]


def test_cas_pratiques():
    at = page("cas_pratiques")
    for c in content.charger("exercices"):
        at.selectbox(key="cas").set_value(c["id"]).run()
        at.number_input(key=f"num_{c['id']}").set_value(float(c["valeur"]))
        ok(bouton(at, "Corriger").click().run())
        assert at.success


def test_quiz_final_sur_100():
    at = page("quiz")
    graine = at.session_state["graine_final"]
    qs = quiz.tirer(quiz.banque(), graine, config.NB_QUESTIONS_FINAL)
    assert len(qs) == 20 and {q["module"] for q in qs} >= set(range(1, 10))
    for q in qs:
        k = f"final_{graine}_{q['id']}"
        if q["type"] in ("calcul", "cas"):
            at.number_input(key=k).set_value(float(q["valeur"]))
        else:
            at.radio(key=k).set_value(q["reponse"])
    ok([b for b in at.button if b.label.startswith("Terminer")][-1].click().run())
    assert db.resultats("invite-test", "final")[-1]["note"] == 100
    ok(bouton(at, "🔄").click().run())


def test_professeur():
    at = page("professeur")
    for i in range(4):
        ok(at.button(key=f"sug{i}").click().run())
    ok(at.chat_input[0].set_value("Quel est le cours actuel de Sonatel ?").run())
    ok(bouton(at, "Effacer").click().run())


def test_reponses_du_professeur():
    r = tutor.repondre_hors_ligne("Une action coûte 5 000 FCFA et donne 400 FCFA de dividende : quel rendement ?",
                                  "Débutant")
    assert "8,00 %" in r["texte"]
    assert "n'en invente pas" in tutor.repondre_hors_ligne("Cours actuel de Sonatel ?", "Débutant")["texte"]
    assert "garantis" in tutor.repondre_hors_ligne("Le dividende est garanti ?", "Débutant")["texte"]
    assert "ne rien inventer" in tutor.repondre_hors_ligne("recette du poulet braisé", "Débutant")["texte"]


def test_calculs():
    d = calc.dividendes(100, 5000, 400, 10)
    assert (d["investi"], d["dividende_brut"], d["rendement"], round(d["valeur"])) == (500_000, 40_000, 8, 550_000)
    t = calc.echeancier_obligation(1_000_000, 6, 5, 1)
    assert t["Intérêt"].sum() == 300_000 and t["Flux total"].sum() == 1_300_000
    a = calc.echeancier_obligation(1_000_000, 6, 5, 1, amortissable=True)
    assert round(a["Intérêt"].sum()) == 180_000 and round(a["Remboursement"].sum()) == 1_000_000
    assert round(calc.rendement_actuariel(1_000_000, list(t["Flux total"]), 1), 3) == 6
    with pytest.raises(ValueError):
        calc.dividendes(0, 1, 1)


def test_sauvegarde_et_profil():
    db.ouvrir_profil("Awa", "1234")
    with pytest.raises(ValueError):
        db.ouvrir_profil("Awa", "0000")
    db.terminer_lecon("Awa", "M1L01")
    sauvegarde = db.exporter("Awa")
    db.importer("Koffi", sauvegarde)
    assert db.lecons_terminees("Koffi") == {"M1L01"}
    with pytest.raises(ValueError):
        db.importer("Koffi", "{}")
    assert db.lecons_terminees("Koffi") == {"M1L01"}


def test_contenus_et_pdf():
    for nom in content.FICHIERS:
        content.valider(nom, content.charger(nom))
    content.valider_societes(content.societes())
    assert pdf_generator.cours_pdf("T", content.lecons()).startswith(b"%PDF")
    assert pdf_generator.glossaire_pdf(content.charger("glossaire")).startswith(b"%PDF")
    assert pdf_generator.revision_pdf("R", content.lecons(5)).startswith(b"%PDF")
    assert pdf_generator.attestation_pdf("Awa", "réussite", 90, .9, "ABC").startswith(b"%PDF")


def test_administration(monkeypatch):
    at = AppTest.from_function(_script, args=("administration",), default_timeout=60)
    at.secrets["ADMIN_PASSWORD"] = "secret-de-test"
    at.run()
    at.text_input[0].set_value("mauvais")
    ok(bouton(at, "Se connecter").click().run())
    assert at.error
    at.text_input[0].set_value("secret-de-test")
    ok(bouton(at, "Se connecter").click().run())
    assert at.selectbox
    # ajout, modification puis suppression d'un exercice
    at.selectbox[0].set_value("Exercices (cas pratiques)").run()
    for zone, texte in zip(at.text_area, ["Titre test", "Situation test", "Correction test"]):
        zone.set_value(texte)
    ok(bouton(at, "Enregistrer").click().run())
    ajoute = [c for c in content.charger("exercices") if c["titre"] == "Titre test"]
    assert ajoute
    at.selectbox(key="elt_exercices").set_value(ajoute[0]["id"]).run()
    ok(at.checkbox[0].check().run())
    ok(bouton(at, "🗑️").click().run())
    assert not [c for c in content.charger("exercices") if c["titre"] == "Titre test"]
    for type_ in ["Cours", "Quiz (banque de questions)", "Glossaire"]:
        ok(at.selectbox[0].set_value(type_).run())
