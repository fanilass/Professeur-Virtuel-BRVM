"""Configuration centrale de l'application."""
from pathlib import Path

RACINE = Path(__file__).parent
DOSSIER_DATA = RACINE / "data"
DOSSIER_ASSETS = RACINE / "assets"
BASE_SQLITE = DOSSIER_DATA / "apprentissage.db"

TITRE = "MON PROFESSEUR DE BOURSE"
SOUS_TITRE = "Comprendre, apprendre et investir à la BRVM"

BLEU = "#0B4F8A"
VERT = "#12875A"
PALETTE = [BLEU, VERT, "#E08A00", "#7A52A8", "#C0392B", "#1496A6", "#8C6D46", "#5C6B7A"]

CAPITAL_INITIAL = 1_000_000
FRAIS_SIMULATION_DEFAUT = 1.0      # en %, hypothèse pédagogique
VARIATION_MAX = 0.075              # amplitude quotidienne simulée
SEUIL_REUSSITE = 70                # note /100 au test final
PART_COURS_REUSSITE = 0.80
PART_COURS_PARTICIPATION = 0.50
NB_QUESTIONS_FINAL = 20

NIVEAUX = ["Débutant", "Intermédiaire", "Avancé"]

# numéro -> (clé, titre, icône)
MODULES = {
    1: ("decouverte", "Découvrir la bourse", "🔎"),
    2: ("brvm", "Comprendre la BRVM", "🌍"),
    3: ("vocabulaire", "Le vocabulaire boursier", "📖"),
    4: ("actions", "Actions et dividendes", "📈"),
    5: ("obligations", "Les obligations", "🧾"),
    6: ("investir", "Acheter et vendre à la BRVM", "🛒"),
    7: ("analyse", "Analyser une action", "🔬"),
    8: ("indices", "Indices et indicateurs", "🌡️"),
    9: ("portefeuille", "Portefeuille et risques", "🧺"),
    10: ("simulateur", "Simulateur de bourse", "🎮"),
    11: ("cas", "Cas pratiques", "🧩"),
    12: ("evaluation", "Évaluation et attestation", "🎓"),
}
