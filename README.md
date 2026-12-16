# Mon Professeur de Bourse — comprendre et apprendre la BRVM

Application pédagogique en français pour découvrir les marchés financiers de l’UEMOA et apprendre à lire les notions essentielles de la BRVM. Elle réunit un parcours progressif, des exercices corrigés, des outils de calcul, une simulation sans argent réel et un professeur virtuel qui s’appuie sur les contenus du cours.

> **Important :** cette application est un support de formation. Les sociétés et cours du simulateur sont fictifs. Elle ne fournit pas de conseil financier, ne transmet aucun ordre et n’est pas un service officiel de la BRVM.

## Démarrer sur ordinateur

Python 3.11 ou plus récent est recommandé. Dans un terminal ouvert dans le dossier du projet :

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# macOS / Linux : source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Le navigateur s’ouvre sur l’application locale. Pour arrêter le serveur, revenez au terminal et utilisez `Ctrl+C`. Les données de progression locale sont stockées dans `data/apprentissage.db`.

## Parcours pédagogique

Les 12 modules suivent un ordre conseillé :

1. découvrir à quoi sert un marché financier ;
2. comprendre la BRVM, les pays de l’UEMOA et les acteurs ;
3. apprendre le vocabulaire boursier ;
4. distinguer action, cours, dividende et rendement ;
5. comprendre une obligation, son coupon et son remboursement ;
6. suivre les étapes d’un ordre d’achat ou de vente ;
7. lire quelques ratios et observer une série de cours ;
8. interpréter un indice et ses variations ;
9. réfléchir à la répartition et au risque d’un portefeuille ;
10. expérimenter dans un portefeuille virtuel ;
11. résoudre des cas pratiques ;
12. revoir les notions avec l’évaluation finale.

Chaque leçon est disponible à trois niveaux : **Débutant** présente l’idée centrale en termes simples ; **Intermédiaire** ajoute des précisions ; **Avancé** introduit les nuances et le vocabulaire plus technique. Un exemple chiffré en FCFA, une image à retenir et une question de compréhension accompagnent les leçons. Une réponse correcte valide la leçon ; en cas d’erreur, l’explication permet de réessayer.

L’accueil suit les leçons validées et le dernier cours consulté. Vous pouvez avancer ou revenir d’une leçon à l’autre, ajouter une leçon aux favoris, rechercher un terme et télécharger un cours ou une fiche de révision en PDF. Le niveau d’explication est conservé dans les réglages du profil.

## Outils et limites pédagogiques

- **Dividendes :** estimation du montant brut, du rendement et d’une valeur théorique selon une variation saisie.
- **Obligations :** comparaison de profils de remboursement et estimation des coupons selon les hypothèses de l’exercice.
- **Analyse financière :** calcul de ratios et exploration de cours fournis par l’utilisateur ; les données importées ne sont pas vérifiées.
- **Indices et portefeuille :** exercices de lecture et de répartition. Un indicateur historique ne prédit pas un rendement futur.
- **Simulateur :** portefeuille virtuel initial de 1 000 000 FCFA, sans connexion à la BRVM ni valeur monétaire.
- **Calculatrices :** capitalisation, seuil de rentabilité avec frais supposés et rendement annualisé. Les résultats dépendent des hypothèses saisies.
- **Professeur virtuel :** sans clé API, recherche dans le cours et calculs guidés. Avec une clé facultative, une question peut être envoyée au fournisseur d’IA ; le texte affiché prévient l’utilisateur.

Les frais, taux et mouvements utilisés dans les exercices sont des hypothèses pédagogiques. Les frais réels, règles de cotation, calendriers, fiscalité et cours doivent être vérifiés auprès de sources à jour et des intermédiaires concernés. L’application ne reçoit pas de flux de cours en direct.

## Utiliser sur Android et iPhone

Déployez d’abord l’application sur une adresse HTTPS accessible depuis le téléphone, puis ouvrez sa page **Installer sur mobile** : elle donne la procédure détaillée pour Android/Chrome et iPhone/Safari. Sur Android, choisir **Installer l’application** ou **Ajouter à l’écran d’accueil** dans le menu Chrome. Sur iPhone, toucher **Partager**, puis **Sur l’écran d’accueil** dans Safari.

Cette procédure crée un raccourci ouvrant l’application web dans une fenêtre dédiée. Elle n’installe pas une application native depuis Google Play ou l’App Store et ne rend pas les cours disponibles hors connexion. Une connexion Internet reste nécessaire.

## Déploiement Streamlit Community Cloud

1. Publiez le contenu du projet dans un dépôt GitHub privé ou public et vérifiez que `app.py`, `requirements.txt` et `.streamlit/config.toml` sont à la racine attendue.
2. Dans Streamlit Community Cloud, créez une application en choisissant le dépôt, la branche et `app.py`.
3. Dans les paramètres **Secrets**, ajoutez seulement les secrets nécessaires. Exemple :

   ```toml
   ADMIN_PASSWORD = "choisir-un-secret-long-et-unique"
   # ANTHROPIC_API_KEY = "votre-cle-si-vous-activez-le-professeur-IA"
   ```

4. Déployez, ouvrez le lien HTTPS depuis le téléphone et suivez les instructions de la page mobile.

Ne publiez jamais `.streamlit/secrets.toml`, une clé d’API ou un mot de passe dans GitHub. Le fichier `.streamlit/secrets.toml.example` sert de modèle sans secrets actifs.

### Persistance et accès public

Le déploiement Streamlit Community Cloud ne constitue pas une base de données durable : fichiers SQLite et contenus modifiés par l’administration peuvent disparaître lors d’un redémarrage ou d’une nouvelle version. Pour une utilisation réelle avec plusieurs apprenants, reliez les profils à une base de données hébergée et prévoyez une politique de sauvegarde. Les profils actuels utilisent un nom et un code ; ils sont prévus pour un usage pédagogique léger et ne doivent pas protéger des données sensibles.

Si vous activez le professeur IA, chaque question sélectionnée pour ce mode est transmise à l’API configurée et peut générer des coûts. Définissez des limites de dépense et informez les utilisateurs avant d’ouvrir l’application au public.

## Arborescence

| Chemin | Rôle |
|---|---|
| `app.py`, `config.py` | Configuration commune, navigation et affichage adaptatif |
| `modules/` | Accueil, 12 modules de cours, progression, administration et aide mobile |
| `utils/content.py` | Lecture et validation des cours et questions JSON |
| `utils/database.py` | Profils pédagogiques, progression, résultats, favoris et portefeuille fictif |
| `utils/calculations.py`, `utils/charts.py` | Formules pédagogiques et graphiques |
| `utils/tutor.py` | Recherche dans les cours, calculs guidés et option IA |
| `utils/pdf_generator.py` | Supports de cours, glossaire, fiches et attestations pédagogiques |
| `data/` | Cours, quiz, exercices, glossaire et données de simulation fictives |
| `assets/logo.png` | Logo BRVM fourni pour l’application |
| `docs/` | Installation, utilisation et déploiement |

## Administration des contenus

L’administration reste désactivée tant que `ADMIN_PASSWORD` n’est pas présent dans les secrets du serveur ou dans le fichier local non publié `.streamlit/secrets.toml`. Elle permet de modifier les cours, quiz, exercices, glossaire et données de simulation. Conservez une copie des fichiers JSON avant toute modification et validez leur cohérence après téléchargement.

## Documentation complémentaire

- [Installation sous Windows](docs/installation_windows.md)
- [Déploiement Streamlit Cloud](docs/deploiement_streamlit_cloud.md)
- [Manuel d’utilisation](docs/manuel_utilisation.md)
- [Installation sur téléphone](docs/installation_mobile.md)

## Vérifications éditoriales à planifier

Les mentions de cours ou de fonctionnement réel doivent être datées et contrôlées avant une nouvelle diffusion. Les repères actuellement présents dans les contenus ont été renseignés en décembre 2026 ; ils ne constituent pas une confirmation de règles aujourd’hui en vigueur. Les limites sont exposées dans l’application et dans le manuel afin de distinguer clairement exemples, hypothèses et données observées.
