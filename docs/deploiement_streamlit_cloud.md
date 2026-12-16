# Déploiement sur Streamlit Community Cloud

1. Créez ou choisissez un dépôt GitHub et envoyez-y le projet (`app.py` à la racine). Vérifiez que `.streamlit/config.toml` et `requirements.txt` sont présents.
2. Ne publiez jamais `.streamlit/secrets.toml`, une clé d’API, un mot de passe ou une base contenant des profils. Le modèle `secrets.toml.example` ne contient aucun secret actif.
3. Sur Streamlit Community Cloud, connectez le dépôt, choisissez branche et fichier principal `app.py`, puis déployez.
4. Dans les secrets du déploiement, définissez uniquement les options nécessaires :

   ```toml
   ADMIN_PASSWORD = "un-secret-long-et-unique"
   # ANTHROPIC_API_KEY = "votre-cle-si-vous-activez-le-professeur-IA"
   ```

5. Après le premier démarrage, vérifiez le parcours, puis ouvrez l’URL HTTPS sur un téléphone et suivez la page **Installer sur mobile**.

## Limites d’hébergement

La base SQLite et les contenus modifiés en ligne sont stockés sur le système de fichiers de l’application. Un redémarrage, une reconstruction ou une mise à jour peut les faire disparaître. Pour conserver durablement des profils, utilisez une base hébergée (par exemple PostgreSQL) et définissez sauvegardes, contrôle d’accès, rétention et restauration.

Les profils sont protégés par nom et code à usage pédagogique. Ils n’offrent pas la gestion d’identité, la récupération de compte, ni la sécurité attendue pour des données sensibles. Une application ouverte au public doit prévoir une limite d’usage et de stockage.

Si le mode IA est activé, les questions envoyées sont transmises à l’API configurée et entraînent potentiellement des coûts. Informez les apprenants, contrôlez la dépense chez le fournisseur et gardez le mode hors ligne disponible.

## Installation sur téléphone

Streamlit fournit ici une application web accessible en HTTPS. Les utilisateurs ajoutent son raccourci depuis Chrome sur Android ou Safari sur iOS ; les étapes sont décrites dans [installation_mobile.md](installation_mobile.md). Le dépôt ne compile pas d’APK ou de binaire iOS et ne publie rien dans les boutiques d’applications. La connexion Internet reste nécessaire.
