# Installation sous Windows

1. Installez **Python 3.11** ou plus récent depuis https://www.python.org/downloads/ et cochez
   **« Add python.exe to PATH »**.
2. Décompressez l'archive, par exemple dans `C:\mon_professeur_de_bourse`.
3. Ouvrez **PowerShell** :
   ```powershell
   cd C:\mon_professeur_de_bourse
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. Pour l'administration (facultatif) :
   ```powershell
   copy .streamlit\secrets.toml.example .streamlit\secrets.toml
   notepad .streamlit\secrets.toml
   ```
   Remplacez le mot de passe. Ajoutez `ANTHROPIC_API_KEY` seulement si vous voulez l'assistant IA
   (service payant d'Anthropic ; la clé se crée dans la console développeur).
5. Lancez : `streamlit run app.py`. Le navigateur ouvre http://localhost:8501. Arrêt : `Ctrl + C`.

Les fois suivantes : `cd` dans le dossier, `.\.venv\Scripts\Activate.ps1`, `streamlit run app.py`.

## Dépannage
| Problème | Solution |
|---|---|
| Activation refusée (« exécution de scripts désactivée ») | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `py` ou `streamlit` introuvable | Réinstallez Python avec « Add to PATH » ; essayez `python -m streamlit run app.py` |
| Port occupé | `streamlit run app.py --server.port 8502` |
