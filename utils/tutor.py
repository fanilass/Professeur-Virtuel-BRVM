"""Moteur du professeur virtuel : mode hors ligne (sans API) et mode IA facultatif."""
from __future__ import annotations

import json
import math
import re
import unicodedata
import urllib.error
import urllib.request
from collections import Counter

from utils import content
from utils.calculations import fcfa, pct

VIDES = set("""le la les un une des de du d l a au aux et ou en que qui quoi est ce se sa son ses pour par sur dans
avec je tu il elle on nous vous ils me mon ma mes comment pourquoi quand combien quel quelle quels quelles
c s y qu ce j n m t ne pas plus peut quoi donne vaut coute faire fait suis etre avoir explique expliquer moi bourse veux dire signifie""".split())


def normaliser(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def mots(t: str) -> list[str]:
    bruts = re.findall(r"[a-z0-9]+", normaliser(t))
    return [m[:-1] if len(m) > 3 and m.endswith("s") else m for m in bruts if m not in VIDES]


def nombres(t: str) -> list[float]:
    """Extrait les nombres écrits à la française (5 000 ; 7,5)."""
    trouves = re.findall(r"\d{1,3}(?:[   ]\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?", t)
    return [float(re.sub(r"\s", "", x).replace(",", ".")) for x in trouves]


def _montant_associe(question: str, motifs: tuple[str, ...]) -> float | None:
    """Repère un nombre près de son libellé; favorise les nombres suivis de FCFA."""
    t = normaliser(question)
    motif_nombre = r"\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?"
    candidats = []
    for motif in motifs:
        for libelle in re.finditer(motif, t):
            for valeur in re.finditer(motif_nombre, t):
                if valeur.start() >= libelle.end():
                    distance = valeur.start() - libelle.end()
                elif valeur.end() <= libelle.start():
                    distance = libelle.start() - valeur.end()
                else:
                    distance = 0
                if distance > 48:
                    continue
                suite = t[valeur.end():valeur.end() + 12]
                score = distance - (16 if re.match(r"\s*(?:fcfa|f\s*cfa)\b", suite) else 0)
                nombre = float(re.sub(r"\s", "", valeur.group()).replace(",", "."))
                candidats.append((score, nombre))
    return min(candidats, default=(0, None), key=lambda x: x[0])[1]


def rechercher(question: str, limite: int = 3) -> list[tuple[float, dict]]:
    """Recherche TF-IDF dans les cours et le glossaire ; le titre pèse davantage."""
    docs = []
    for c in content.lecons():
        docs.append((c, mots((c["titre"] + " ") * 4 + c["simple"] + " " + c["intermediaire"])))
    for g in content.charger("glossaire"):
        docs.append((g, mots((g["terme"] + " ") * 6 + g["definition"] + " " + g["debutant"])))
    df = Counter(m for _, d in docs for m in set(d))
    idf = {m: math.log((1 + len(docs)) / (1 + n)) + 1 for m, n in df.items()}

    def vecteur(liste):
        v = {m: (1 + math.log(n)) * idf.get(m, 0) for m, n in Counter(liste).items()}
        norme = math.sqrt(sum(x * x for x in v.values())) or 1
        return {m: x / norme for m, x in v.items()}

    termes = set(mots(question))
    q = vecteur(mots(question))
    scores = [(sum(q[m] * vd.get(m, 0) for m in q), d) for d, vd in
              ((d, vecteur(ms)) for d, ms in docs)
              if len(termes & vd.keys()) * 2 >= len(termes)]     # au moins la moitié des mots reconnus
    return sorted((s for s in scores if s[0] > 0.08), key=lambda s: -s[0])[:limite]


def calcul_guide(question: str) -> str | None:
    """Reconnaît les calculs courants et les décompose étape par étape."""
    t, n = normaliser(question), nombres(question)
    if len(n) < 2:
        return None
    if "rendement" in t and "dividende" in t:
        prix = _montant_associe(question, (r"\bprix\b", r"\bcours\b", r"\bcoute\w*\b", r"\bachet\w*\b"))
        div = _montant_associe(question, (r"\bdividende\w*\b",))
        if prix is None or div is None:
            if len(n) != 2:
                return None
            prix, div = max(n), min(n)
        if prix > 0:
            return (f"**Calcul du rendement**\n\n1. Prix de l'action : {fcfa(prix)}\n2. Dividende : {fcfa(div)}\n"
                    f"3. Rendement = dividende ÷ prix × 100 = {div:g} ÷ {prix:g} × 100 = **{pct(div / prix * 100)}**\n\n"
                    "J'ai supposé que le plus grand nombre est le prix. Ce rendement n'est pas garanti.")
    if re.search(r"\bper\b", t) and re.search(r"bpa|benefice", t):
        cours = _montant_associe(question, (r"\bcours\b", r"\bprix\b"))
        bpa = _montant_associe(question, (r"\bbpa\b", r"benefice\s+par\s+action"))
        if cours is None or bpa is None:
            if len(n) != 2:
                return None
            cours, bpa = max(n), min(n)
        if bpa > 0:
            return (f"**Calcul du PER**\n\n1. Cours : {fcfa(cours)}\n2. Bénéfice par action : {fcfa(bpa)}\n"
                    f"3. PER = cours ÷ BPA = {cours:g} ÷ {bpa:g} = **{cours / bpa:.2f}**")
    if re.search(r"achet", t) and re.search(r"vaut|vend|plus.?value|moins.?value|cote", t):
        achat = _montant_associe(question, (r"\bachet\w*\b", r"\bachat\b", r"\bacquis\w*\b"))
        vente = _montant_associe(question, (r"\bvaut\w*\b", r"\bvend\w*\b", r"\bcote\w*\b"))
        if achat is None or vente is None:
            if len(n) != 2:
                return None
            achat, vente = n
        if achat > 0:
            d = vente - achat
            return (f"**{'Plus' if d >= 0 else 'Moins'}-value**\n\n1. Prix d'achat : {fcfa(achat)}\n"
                    f"2. Prix actuel ou de vente : {fcfa(vente)}\n3. Différence : {fcfa(d)}\n"
                    f"4. En pourcentage : {d:g} ÷ {achat:g} × 100 = **{pct(d / achat * 100)}**\n\n"
                    "Résultat avant frais et fiscalité.")
    if "%" in question and re.search(r"\bans?\b|interet|coupon|obligation", t):
        montant = max(n)
        taux = re.search(r"(\d+(?:[.,]\d+)?)\s*%", question)
        duree = re.search(r"(\d+)\s*ans?\b", t)
        if taux and montant > 0:
            tx, annees = float(taux.group(1).replace(",", ".")), int(duree.group(1)) if duree else 1
            coupon = montant * tx / 100
            return (f"**Intérêts (remboursement du capital à la fin)**\n\n1. Montant : {fcfa(montant)}\n"
                    f"2. Intérêt annuel : {montant:g} × {tx:g} % = {fcfa(coupon)}\n"
                    f"3. Sur {annees} an(s) : **{fcfa(coupon * annees)}** d'intérêts\n"
                    f"4. Total reçu avec le capital : {fcfa(montant + coupon * annees)}")
    return None


ERREURS = [
    (r"(gain|benefice|dividende|rendement|profit)s?.{0,25}(garanti|assure|sur\b)|sans (aucun )?risque",
     "⚠️ **Petite correction :** en bourse, ni le gain ni le dividende ne sont garantis. Méfiez-vous de "
     "toute personne qui promet un rendement sûr."),
    (r"action.{0,20}(est|c'est) (un )?pret",
     "⚠️ **Petite correction :** une action n'est pas un prêt, c'est une part de propriété. Le prêt, c'est l'obligation."),
    (r"dividende.{0,20}obligatoire",
     "⚠️ **Petite correction :** le dividende n'est pas obligatoire ; l'assemblée générale en décide."),
    (r"(cours|prix|action).{0,10}(bas|petit).{0,25}(pas cher|bonne affaire)",
     "⚠️ **Petite correction :** un cours bas ne signifie pas « pas cher ». Il faut le comparer au bénéfice (PER)."),
]


def repondre_hors_ligne(question: str, niveau: str) -> dict:
    """Construit une réponse à partir des seuls contenus du cours."""
    t = normaliser(question)
    avertissements = [msg for motif, msg in ERREURS if re.search(motif, t)]
    if re.search(r"(quelle|quel) (action|titre|valeur).{0,30}(acheter|investir)|dois.?je (acheter|vendre)|conseill", t):
        avertissements.append("Je ne donne pas de recommandation d'achat ou de vente. Je peux vous apprendre à "
                              "analyser une valeur (module 7) pour décider vous-même.")
    if re.search(r"(cours|prix|valeur|combien vaut|cote).{0,40}(aujourd|actuel|en ce moment|maintenant|hier)|"
                 r"combien (vaut|coute) (l'action )?(sonatel|orange|ecobank|boa|sgbci|onatel|palm)", t):
        avertissements.append("Je n'ai pas les cours en direct et je n'en invente pas. Consultez le Bulletin "
                              "Officiel de la Cote sur www.brvm.org ou votre SGI.")
    calcul = calcul_guide(question)
    trouves = rechercher(question)
    blocs, modules, exercice = [], [], None
    if calcul:
        blocs.append(calcul)
    if trouves:
        d = trouves[0][1]
        titre = d.get("titre") or d.get("terme")
        texte = [f"**{titre}**", d.get("simple") or f"{d['definition']} {d['debutant']}"]
        if niveau != "Débutant" and d.get("intermediaire"):
            texte.append(d["intermediaire"])
        if niveau == "Avancé" and d.get("avance"):
            texte.append(d["avance"])
        texte.append(f"💡 **Exemple :** {d['exemple']}")
        if not calcul:
            blocs.append("\n\n".join(texte))
        exercice = d["question"]["enonce"]
        for _, x in trouves:
            m = x.get("module", 3)
            if m not in modules:
                modules.append(m)
    if not blocs and not avertissements:
        blocs.append("Je n'ai pas trouvé cette notion dans le cours, et je préfère ne rien inventer. "
                     "Reformulez avec un mot-clé (dividende, obligation, PER, SGI, indice…) ou parcourez "
                     "le dictionnaire du module 3.")
    return {"texte": "\n\n".join(avertissements + blocs), "modules": modules, "exercice": exercice,
            "mode": "cours"}


def repondre_ia(question: str, niveau: str, cle: str, modele: str) -> dict:
    """Interroge l'API Anthropic en lui fournissant des extraits du cours."""
    base = repondre_hors_ligne(question, niveau)
    extraits = [{k: d.get(k) for k in ("titre", "terme", "simple", "intermediaire", "definition", "exemple")
                 if d.get(k)} for _, d in rechercher(question, 4)]
    consigne = (
        "Tu es un professeur de bourse patient, spécialiste de la BRVM et de l'UEMOA. Réponds en français simple, "
        f"au niveau {niveau}. Explique les termes techniques, donne des exemples en FCFA, décompose les calculs "
        "étape par étape, corrige les erreurs de compréhension et propose un exercice. N'invente jamais de cours, "
        "de résultats, de taux ni de référence réglementaire : si tu ne sais pas, dis-le et renvoie vers "
        "www.brvm.org ou l'AMF-UMOA. Ne recommande pas d'acheter ou vendre une valeur précise.\n"
        "Extraits du cours (référence prioritaire) : " + json.dumps(extraits, ensure_ascii=False))
    corps = json.dumps({"model": modele, "max_tokens": 1200, "system": consigne,
                        "messages": [{"role": "user", "content": question[:2000]}]}).encode()
    requete = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=corps,
        headers={"x-api-key": cle, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(requete, timeout=60) as rep:
            data = json.load(rep)
        texte = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        if not texte:
            raise ValueError("réponse vide")
        return {**base, "texte": texte, "mode": "ia"}
    except (urllib.error.URLError, OSError, ValueError) as err:
        base["texte"] = f"_L'assistant IA est indisponible ({err}). Voici la réponse du cours._\n\n" + base["texte"]
        return base
