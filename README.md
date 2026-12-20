# ₿ Crypto Website Automation

Application Streamlit qui récupère les données des principales cryptomonnaies
grâce à l'API CoinMarketCap, affiche l'historique des prix et permet de
télécharger les résultats en CSV.

## Lancer l'application en local

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Déployer sur Streamlit Community Cloud

1. Pousser ce dossier dans un dépôt GitHub.
2. Sur Streamlit Community Cloud, choisir le dépôt et le fichier `streamlit_app.py`.
3. Ajouter le secret `CMC_API_KEY`.
4. Déployer.

Application en ligne : <https://crypto-website-automation.streamlit.app>

## Fichiers

- `streamlit_app.py` : l'application complète.
- `requirements.txt` : les dépendances (`streamlit`, `pandas`, `requests`).
- `pyproject.toml` : les mêmes dépendances pour `uv`.
