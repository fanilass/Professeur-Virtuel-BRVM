"""Graphiques Plotly réutilisables."""
from __future__ import annotations

import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from config import BLEU, DOSSIER_ASSETS, PALETTE, VERT


def _habiller(fig: go.Figure, titre: str, hauteur: int = 380) -> go.Figure:
    fig.update_layout(title=titre, height=hauteur, margin=dict(l=10, r=10, t=50, b=10),
                      colorway=PALETTE, legend=dict(orientation="h", y=-0.2))
    return fig


def lignes(df: pd.DataFrame, x: str, y: list[str], titre: str, axe_y: str = "") -> go.Figure:
    fig = go.Figure([go.Scatter(x=df[x], y=df[c], name=c, mode="lines") for c in y])
    fig.update_yaxes(title=axe_y)
    return _habiller(fig, titre)


def barres(x, y, titre: str, noms_couleurs: str = BLEU, axe_y: str = "") -> go.Figure:
    fig = go.Figure(go.Bar(x=list(x), y=list(y), marker_color=noms_couleurs))
    fig.update_yaxes(title=axe_y)
    return _habiller(fig, titre, 340)


def camembert(noms, valeurs, titre: str) -> go.Figure:
    fig = px.pie(names=list(noms), values=list(valeurs), hole=0.45, color_discrete_sequence=PALETTE)
    return _habiller(fig, titre)


def technique(d: pd.DataFrame, courte: int, longue: int, titre: str) -> go.Figure:
    """Cours, moyennes mobiles, support, résistance et volumes."""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.04)
    for col, style in [("cours", dict(color=BLEU, width=2)), (f"MM{courte}", dict(color=VERT)),
                       (f"MM{longue}", dict(color="#E08A00")), ("support", dict(color="#888", dash="dot")),
                       ("resistance", dict(color="#C0392B", dash="dot"))]:
        fig.add_trace(go.Scatter(x=d["date"], y=d[col], name=col, line=style), row=1, col=1)
    if "volume" in d:
        fig.add_trace(go.Bar(x=d["date"], y=d["volume"], name="volume", marker_color=VERT), row=2, col=1)
    return _habiller(fig, titre, 520)


def carte_uemoa() -> go.Figure:
    """Carte intégrée (contours Natural Earth) : aucun téléchargement externe nécessaire."""
    pays = json.loads((DOSSIER_ASSETS / "uemoa_carte.json").read_text(encoding="utf-8"))
    etiquettes = {"Bénin": (2.3, 9.6), "Burkina Faso": (-1.6, 12.4), "Côte d'Ivoire": (-5.6, 7.8),
                  "Guinée-Bissau": (-17.6, 11.2), "Mali": (-2.5, 17.8), "Niger": (9.4, 17.4),
                  "Sénégal": (-14.6, 14.7), "Togo": (0.9, 5.4)}
    fig = go.Figure()
    for i, (nom, polygones) in enumerate(pays.items()):
        for poly in polygones:
            fig.add_trace(go.Scatter(x=[p[0] for p in poly], y=[p[1] for p in poly], mode="lines", fill="toself",
                                     fillcolor=VERT if i % 2 else BLEU, line=dict(color="#FFFFFF", width=1),
                                     name=nom, hoveron="fills", hoverinfo="name", showlegend=False))
    for nom, (x, y) in etiquettes.items():
        fig.add_annotation(x=x, y=y, text=nom, showarrow=False, font=dict(size=12, color="#102A43"),
                           bgcolor="rgba(255,255,255,0.85)")
    fig.add_trace(go.Scatter(x=[-4.03], y=[5.34], mode="markers+text", text=["Abidjan (BRVM)"],
                             textposition="bottom center", marker=dict(size=15, color="#E08A00", symbol="star"),
                             showlegend=False, hoverinfo="text"))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    return _habiller(fig, "Les huit pays de l'UEMOA", 520)
