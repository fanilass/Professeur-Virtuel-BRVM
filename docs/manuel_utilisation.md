# Manuel d’utilisation

## Première visite et profil

L’accueil présente les 12 modules, l’avancement général, le nombre de modules achevés et la meilleure note au test final. Choisissez **Commencer mon apprentissage** pour ouvrir le premier cours, ou **Reprendre** pour revenir au dernier cours consulté.

Sans profil, une progression d’invité est conservée dans la base du serveur pour la session en cours, mais peut ne pas être retrouvée après fermeture ou redémarrage. Pour rattacher le travail à un profil, ouvrez **Mon profil** dans le menu latéral, entrez un nom/pseudonyme et un code d’au moins quatre caractères. Un profil est partagé par nom sur l’instance : réutilisez le même code pour retrouver les données. Le code est un mécanisme léger, pas une protection adaptée à des informations sensibles.

## Choisir le niveau d’explication

Le sélecteur du menu latéral adapte les détails affichés dans les leçons :

- **Débutant** : définition courte, mots courants et exemple de base ;
- **Intermédiaire** : approfondissement de la notion et de son fonctionnement ;
- **Avancé** : vocabulaire et nuances supplémentaires.

Le niveau ne change ni les données du simulateur ni les résultats attendus des exercices. Il peut être modifié à tout moment.

## Suivre une leçon

Ouvrez un module puis choisissez une leçon dans la liste. Chaque leçon propose le contenu correspondant au niveau choisi, un exemple chiffré, une image ou un schéma, puis une question de compréhension. Sélectionnez une réponse et validez-la : une bonne réponse marque la leçon comme terminée ; en cas d’erreur, l’explication de la réponse indique le point à revoir, puis vous pouvez recommencer.

Les commandes **Précédente** et **Suivante** naviguent dans le module. Utilisez les favoris pour retrouver les notions importantes, et les boutons PDF pour conserver une fiche hors de l’application. Un PDF téléchargé ne contient que le cours demandé.

## Outils des modules

| Module | Outil ou contenu complémentaire |
|---|---|
| 2 | Carte des pays de l’UEMOA et schéma du parcours d’un ordre |
| 3 | Dictionnaire avec recherche et export du glossaire |
| 4 | Estimation du dividende brut, du rendement et de la valeur selon un scénario |
| 5 | Exercices sur les coupons et les profils de remboursement obligataire |
| 6 | Étapes de passage d’un ordre et exemples de types d’ordres |
| 7 | Ratios fondamentaux et analyse d’une série fictive ou importée |
| 8 | Repères datés et laboratoire de calcul d’indice |
| 9 | Répartition d’un portefeuille et mesure de concentration |
| 10 | Simulateur de bourse virtuelle démarrant à 1 000 000 FCFA |
| 11 | Situations pratiques avec correction détaillée |
| Outils | Recherche, favoris, calculatrices et supports PDF |

Les calculatrices illustrent une formule à partir des valeurs saisies ; elles n’intègrent pas nécessairement frais de marché, fiscalité, liquidité ou conventions propres à une transaction. Vérifiez les paramètres réels avant toute utilisation hors formation.

### Import de cours pour l’analyse (module 7)

Un fichier CSV ou Excel doit au minimum contenir une colonne de date et une colonne de cours. Volume et symbole sont facultatifs. L’écran permet de faire correspondre les colonnes. Les valeurs importées ne sont pas vérifiées et les fractionnements ne sont pas ajustés automatiquement. Ne traitez pas un graphique importé comme une recommandation.

## Professeur virtuel

Sans clé API, le professeur recherche les notions dans le cours, propose un extrait et peut détailler certains calculs (rendement, PER, plus-value et intérêts). Il ne répond pas librement à toutes les questions et signale lorsqu’il ne trouve pas de base suffisante.

Si l’administrateur a configuré une clé et que l’interrupteur IA est activé, la question est envoyée au fournisseur d’IA. L’IA peut se tromper : comparez les réponses avec le cours et les sources officielles. N’y entrez pas de données personnelles ou confidentielles.

## Progression, sauvegarde et évaluation

La page **Ma progression** affiche les résultats et propose l’export ou l’import de la sauvegarde de l’utilisateur. Conservez le fichier exporté en lieu sûr ; importer une sauvegarde remplace les données correspondantes du profil actuel.

La validation de fin de parcours demande au moins 70/100 au test final et 80 % des cours/notions validés. Une attestation de participation peut être disponible après le test et 50 % de progression. Ces documents sont pédagogiques, sans valeur professionnelle ou réglementaire et ne sont délivrés ni par la BRVM ni par l’AMF-UMOA.

## Utilisation sur téléphone

Dans le menu latéral, ouvrez **Installer sur mobile**. Cette page explique comment ajouter le lien sécurisé à l’écran d’accueil sous Android/Chrome et iPhone/Safari. Il s’agit d’un raccourci vers une application web ; une connexion Internet reste nécessaire. Voir aussi [la procédure mobile](installation_mobile.md).

Sur petit écran, le menu latéral peut être replié avec **☰**. Faites défiler horizontalement les onglets et tableaux qui dépassent la largeur de l’écran.

## Administration

L’accès administrateur n’apparaît comme actif que lorsque `ADMIN_PASSWORD` est défini dans `.streamlit/secrets.toml` en local ou dans les secrets du déploiement. Les changements de contenu sont écrits dans `data/`. Faites une copie des fichiers avant modification. Sur Streamlit Cloud, fichiers et SQLite sont éphémères : téléchargez les contenus édités et sauvegardez les profils selon une procédure adaptée.
