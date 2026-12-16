"""Module 6 : acheter et vendre à la BRVM."""
import streamlit as st

from utils import ui

ETAPES = [
    ("Objectifs", "Écrivez votre objectif, votre horizon et la perte que vous pouvez supporter."),
    ("SGI agréée", "Comparez les SGI agréées : frais, minimum, services."),
    ("Compte-titres", "Signez la convention et fournissez vos pièces."),
    ("Alimentation", "Déposez les fonds (titres + frais)."),
    ("Sélection", "Analysez les informations publiées avant de choisir."),
    ("Ordre d'achat", "Précisez quantité, type d'ordre, limite et validité."),
    ("Exécution", "Une contrepartie est nécessaire ; règlement en J+2."),
    ("Suivi", "Contrôlez avis d'opéré et relevés."),
    ("Dividendes", "Ils sont crédités sur votre compte via la SGI."),
    ("Vente", "Passez un ordre de vente selon votre plan."),
]


def page() -> None:
    ui.entete(6, "suivre le parcours complet d'un investisseur, de l'objectif à la vente.")
    a, b, c = st.tabs(["📚 Cours", "🗺️ Schéma interactif", "⚖️ Essayer les types d'ordres"])
    with b:
        choix = st.select_slider("Étape du parcours", range(1, 11), format_func=lambda i: f"{i}. {ETAPES[i - 1][0]}")
        actif = ' fillcolor="#12875A" fontcolor=white'     # étape sélectionnée
        noeuds = "".join(f'e{i}[label="{i}. {n}"{actif if i == choix else ""}];'
                         for i, (n, _) in enumerate(ETAPES, 1))
        liens = "->".join(f"e{i}" for i in range(1, 11))
        st.graphviz_chart('digraph{rankdir=TB; bgcolor="transparent"; node[shape=box style="rounded,filled" '
                          f'fillcolor="#E3EFF9" fontcolor="#102A43"]; {noeuds} {liens}; '
                          '{rank=same; e1; e6} }')
        st.info(f"**Étape {choix} – {ETAPES[choix - 1][0]} :** {ETAPES[choix - 1][1]}")
    with c:
        st.markdown("Carnet d'ordres **fictif** : vendeurs disponibles → 20 titres à 5 000, 30 à 5 050, "
                    "50 à 5 200 FCFA.")
        type_ = st.radio("Type d'ordre d'achat", ["Au marché", "À cours limité", "À la meilleure limite"],
                         horizontal=True)
        qte = st.number_input("Quantité demandée", 1, 200, 40)
        limite = st.number_input("Prix limite (FCFA)", 4000, 6000, 5050, step=5) if type_ == "À cours limité" else None
        carnet = [(5000, 20), (5050, 30), (5200, 50)]
        if type_ == "À la meilleure limite":
            carnet, limite = carnet[:1], carnet[0][0]
        reste, execs = qte, []
        for prix, dispo in carnet:
            if reste and (limite is None or prix <= limite):
                pris = min(reste, dispo)
                execs.append((pris, prix))
                reste -= pris
        if execs:
            servis = sum(q for q, _ in execs)
            moyen = sum(q * p for q, p in execs) / servis
            st.success("Exécuté : " + " ; ".join(f"{q} à {p} FCFA" for q, p in execs) +
                       f" — {servis} titres, prix moyen **{moyen:,.0f} FCFA**.")
        if reste:
            st.warning(f"{reste} titre(s) non exécuté(s)" +
                       (" : ils restent au carnet à votre limite." if limite else " : plus de vendeurs."))
    with a:
        ui.parcours_lecons(6)
