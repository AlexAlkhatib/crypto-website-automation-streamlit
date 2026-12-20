# ============================================================
# APPLICATION STREAMLIT - CRYPTO WEBSITE AUTOMATION
# ============================================================

import streamlit as st
import pandas as pd
import requests
from datetime import datetime


# ------------------------------------------------------------
# 1. CONFIGURATION DE LA PAGE
# ------------------------------------------------------------

st.set_page_config(
    page_title="Crypto Website Automation",
    page_icon="₿",
    layout="wide"
)

# Titre de l'application
st.title("₿ Crypto Website Automation")

st.write(
    "Cette application permet de récupérer les données "
    "des principales cryptomonnaies grâce à l'API CoinMarketCap."
)

st.divider()


# ------------------------------------------------------------
# 2. INITIALISER L'HISTORIQUE
# ------------------------------------------------------------

# Conserver les données collectées pendant la session
if "crypto_history" not in st.session_state:
    st.session_state["crypto_history"] = pd.DataFrame()


# ------------------------------------------------------------
# 3. FONCTION DE RÉCUPÉRATION DES DONNÉES
# ------------------------------------------------------------

def api_runner(api_key, limit=15):

    # URL de l'API CoinMarketCap
    url = (
        "https://pro-api.coinmarketcap.com/"
        "v1/cryptocurrency/listings/latest"
    )

    # Paramètres de la requête
    parameters = {
        "start": "1",
        "limit": limit,
        "convert": "USD"
    }

    # En-têtes contenant la clé API
    headers = {
        "Accepts": "application/json",
        "X-CMC_PRO_API_KEY": api_key
    }

    # Envoyer la requête à CoinMarketCap
    response = requests.get(
        url,
        headers=headers,
        params=parameters,
        timeout=30
    )

    # Vérifier la réponse HTTP
    response.raise_for_status()

    # Convertir la réponse en JSON
    data = response.json()

    # Vérifier si l'API a retourné une erreur
    if data.get("status", {}).get("error_code", 0) != 0:
        message = data.get("status", {}).get(
            "error_message",
            "Erreur inconnue de CoinMarketCap."
        )
        raise ValueError(message)

    # Transformer les données JSON en DataFrame
    df = pd.json_normalize(data["data"])

    # Ajouter la date et l'heure de collecte
    df["Timestamp"] = datetime.now()

    return df


# ------------------------------------------------------------
# 4. CONFIGURATION DANS LA BARRE LATÉRALE
# ------------------------------------------------------------

st.sidebar.header("⚙️ Paramètres")

# Récupérer la clé API depuis les Secrets Streamlit
api_key = st.secrets.get("CMC_API_KEY", "")

# Nombre de cryptomonnaies à récupérer
limit = st.sidebar.selectbox(
    "Nombre de cryptomonnaies",
    [10, 15, 20, 50, 100],
    index=1
)

st.sidebar.info(
    "Les données proviennent de l'API CoinMarketCap."
)


# ------------------------------------------------------------
# 5. BOUTON POUR LANCER LA RÉCUPÉRATION
# ------------------------------------------------------------

st.header("🔄 Récupération des données")

if st.button("Actualiser les données", type="primary"):

    if not api_key:

        st.error(
            "Clé API introuvable. "
            "Configurez CMC_API_KEY dans les Secrets Streamlit."
        )

    else:

        try:
            with st.spinner("Récupération des données en cours..."):

                # Appeler la fonction API
                new_data = api_runner(api_key, limit)

                # Ajouter les nouvelles données à l'historique
                st.session_state["crypto_history"] = pd.concat(
                    [
                        st.session_state["crypto_history"],
                        new_data
                    ],
                    ignore_index=True
                )

            st.success("Données récupérées avec succès !")

        except requests.exceptions.RequestException as e:

            st.error(f"Erreur de connexion à l'API : {e}")

        except ValueError as e:

            st.error(f"Erreur CoinMarketCap : {e}")

        except Exception as e:

            st.error(f"Une erreur est survenue : {e}")


# ------------------------------------------------------------
# 6. AFFICHER LES DONNÉES DES CRYPTOMONNAIES
# ------------------------------------------------------------

history = st.session_state["crypto_history"]

if not history.empty:

    st.divider()

    st.header("📊 Tableau des cryptomonnaies")

    # Récupérer uniquement la dernière collecte
    latest_data = history[
        history["Timestamp"] == history["Timestamp"].max()
    ].copy()

    # Afficher les informations principales
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Cryptomonnaies récupérées",
            len(latest_data)
        )

    with col2:
        st.metric(
            "Collectes effectuées",
            history["Timestamp"].nunique()
        )

    with col3:
        st.metric(
            "Dernière actualisation",
            latest_data["Timestamp"].iloc[0].strftime("%H:%M:%S")
        )

    # Colonnes principales à afficher
    display_columns = [
        "cmc_rank",
        "name",
        "symbol",
        "quote.USD.price",
        "quote.USD.market_cap",
        "quote.USD.volume_24h",
        "quote.USD.percent_change_24h"
    ]

    # Vérifier les colonnes disponibles
    display_columns = [
        col for col in display_columns
        if col in latest_data.columns
    ]

    # Afficher le tableau
    st.dataframe(
        latest_data[display_columns],
        use_container_width=True,
        hide_index=True
    )


    # --------------------------------------------------------
    # 7. AFFICHER LES VARIATIONS DE PRIX
    # --------------------------------------------------------

    st.divider()

    st.header("📈 Analyse des variations")

    # Colonnes contenant les variations en pourcentage
    variation_columns = [
        "quote.USD.percent_change_1h",
        "quote.USD.percent_change_24h",
        "quote.USD.percent_change_7d",
        "quote.USD.percent_change_30d",
        "quote.USD.percent_change_60d",
        "quote.USD.percent_change_90d"
    ]

    # Conserver uniquement les colonnes disponibles
    variation_columns = [
        col for col in variation_columns
        if col in latest_data.columns
    ]

    # Choisir une cryptomonnaie
    selected_crypto = st.selectbox(
        "Sélectionner une cryptomonnaie",
        latest_data["name"].tolist()
    )

    # Récupérer les données de la cryptomonnaie sélectionnée
    crypto_data = latest_data[
        latest_data["name"] == selected_crypto
    ]

    if not crypto_data.empty:

        # Préparer les variations
        variations = crypto_data[
            variation_columns
        ].iloc[0]

        # Créer un tableau lisible
        variations_df = variations.reset_index()

        variations_df.columns = [
            "Période",
            "Variation (%)"
        ]

        # Simplifier les noms des colonnes
        variations_df["Période"] = (
            variations_df["Période"]
            .str.replace(
                "quote.USD.percent_change_",
                "",
                regex=False
            )
        )

        st.dataframe(
            variations_df,
            use_container_width=True,
            hide_index=True
        )


    # --------------------------------------------------------
    # 8. ÉVOLUTION DES PRIX DANS LE TEMPS
    # --------------------------------------------------------

    st.divider()

    st.header("📉 Historique des prix")

    # Sélectionner une cryptomonnaie
    selected_history_crypto = st.selectbox(
        "Choisir une cryptomonnaie pour suivre son prix",
        history["name"].unique(),
        key="history_crypto"
    )

    # Filtrer les collectes de cette cryptomonnaie
    price_history = history[
        history["name"] == selected_history_crypto
    ].copy()

    # Récupérer les prix et les dates
    if "quote.USD.price" in price_history.columns:

        price_history = price_history.sort_values("Timestamp")

        chart_data = price_history[
            ["Timestamp", "quote.USD.price"]
        ].set_index("Timestamp")

        # Afficher le graphique
        st.line_chart(
            chart_data,
            y="quote.USD.price"
        )

    else:
        st.info("Les données de prix ne sont pas disponibles.")


    # --------------------------------------------------------
    # 9. TÉLÉCHARGER LES DONNÉES EN CSV
    # --------------------------------------------------------

    st.divider()

    st.header("⬇️ Télécharger les données")

    # Convertir l'historique en CSV
    csv = history.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Télécharger les données CSV",
        data=csv,
        file_name="Crypto_API_Data.csv",
        mime="text/csv"
    )

    # Effacer l'historique
    if st.button("Effacer l'historique"):

        st.session_state["crypto_history"] = pd.DataFrame()

        st.rerun()

else:

    st.info(
        "Aucune donnée disponible. "
        "Cliquez sur « Actualiser les données » pour commencer."
    )