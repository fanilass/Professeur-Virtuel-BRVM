"""Génération des supports PDF avec ReportLab."""
from __future__ import annotations

import io
import re
from datetime import date
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from config import BLEU, TITRE, VERT

# Les polices standard PDF ne connaissent pas certains symboles
REMPLACEMENTS = {"−": "-", "→": "->", "≥": ">=", "≤": "<=", "Σ": "somme ", "ᵀ": "T", "ₜ": "t", "ₚ": "p",
                 "σ": "sigma ", "₀": "0", "₁": "1", "ᵗ": "^t", " ": " ", "Δ": "delta "}


def _texte(s: str) -> str:
    for a, b in REMPLACEMENTS.items():
        s = s.replace(a, b)
    s = s.encode("cp1252", "ignore").decode("cp1252")
    s = escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    return s.replace("\n", "<br/>")


def _styles() -> dict:
    base = getSampleStyleSheet()
    return {
        "titre": ParagraphStyle("t", parent=base["Title"], textColor=colors.HexColor(BLEU)),
        "h": ParagraphStyle("h", parent=base["Heading2"], textColor=colors.HexColor(VERT)),
        "p": ParagraphStyle("p", parent=base["BodyText"], fontSize=10.5, leading=15, spaceAfter=6),
        "c": ParagraphStyle("c", parent=base["BodyText"], alignment=1, fontSize=14, leading=22),
        "n": ParagraphStyle("n", parent=base["BodyText"], alignment=1, fontSize=8, textColor=colors.grey),
    }


def document(titre: str, sections: list[tuple[str, list[str]]]) -> bytes:
    """PDF à partir de sections (titre, paragraphes)."""
    st_, tampon = _styles(), io.BytesIO()
    flux = [Paragraph(_texte(titre), st_["titre"]), Spacer(1, 0.4 * cm)]
    for entete, paragraphes in sections:
        flux.append(Paragraph(_texte(entete), st_["h"]))
        flux += [Paragraph(_texte(p), st_["p"]) for p in paragraphes if p]
    flux.append(Paragraph(_texte(f"{TITRE} - support pédagogique édité le {date.today():%d/%m/%Y}. "
                                 "Ne constitue pas un conseil en investissement."), st_["n"]))
    SimpleDocTemplate(tampon, pagesize=A4, title=_texte(titre)).build(flux)
    return tampon.getvalue()


def cours_pdf(titre: str, lecons: list[dict]) -> bytes:
    return document(titre, [(c["titre"], [c["simple"], c["intermediaire"], "**Exemple :** " + c["exemple"]])
                            for c in lecons])


def revision_pdf(titre: str, lecons: list[dict]) -> bytes:
    return document(titre, [(c["titre"], [c["simple"], "**Question :** " + c["question"]["enonce"],
                                          "**Réponse :** " + c["question"]["choix"][c["question"]["reponse"]]])
                            for c in lecons])


def glossaire_pdf(termes: list[dict]) -> bytes:
    return document("Glossaire boursier", [(g["terme"], [g["definition"], "**Exemple :** " + g["exemple"]])
                                           for g in sorted(termes, key=lambda g: g["terme"])])


def attestation_pdf(nom: str, type_: str, note: float, part_cours: float, code: str) -> bytes:
    st_, tampon = _styles(), io.BytesIO()

    def cadre(canvas, _doc):
        largeur, hauteur = landscape(A4)
        canvas.setStrokeColor(colors.HexColor(BLEU))
        canvas.setLineWidth(5)
        canvas.rect(1 * cm, 1 * cm, largeur - 2 * cm, hauteur - 2 * cm)

    flux = [Spacer(1, 1.2 * cm), Paragraph(_texte(TITRE), st_["titre"]),
            Paragraph(_texte(f"Attestation de {type_}"), st_["titre"]), Spacer(1, 1 * cm),
            Paragraph("La présente atteste que", st_["c"]),
            Paragraph(f"<b>{_texte(nom)}</b>", st_["c"]),
            Paragraph(_texte(f"a suivi le parcours pédagogique sur la bourse et la BRVM "
                             f"({part_cours:.0%} des cours validés) et obtenu {note:.0f}/100 au test final."),
                      st_["c"]),
            Spacer(1, 1 * cm), Paragraph(_texte(f"Délivrée le {date.today():%d/%m/%Y} - référence {code}"), st_["c"]),
            Spacer(1, 1.5 * cm),
            Paragraph(_texte("Attestation pédagogique délivrée automatiquement. Elle n'a aucune valeur "
                             "professionnelle ou réglementaire et n'est pas émise par la BRVM ni par l'AMF-UMOA."),
                      st_["n"])]
    SimpleDocTemplate(tampon, pagesize=landscape(A4), title="Attestation").build(flux, onFirstPage=cadre)
    return tampon.getvalue()
