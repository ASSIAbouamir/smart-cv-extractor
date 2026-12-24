# Importation des modules nécessaires
import logging
import os

import streamlit as st

# Serveur LM Studio local, modifiable par variables d'environnement
LM_STUDIO_URL = os.getenv("LM_STUDIO_URL", "http://localhost:1234")
MODEL_NAME = os.getenv("LM_STUDIO_MODEL", "gemma-3-1b-it")


# Configuration du journal de bord
def setup_logging():
    logging.basicConfig(level=logging.INFO)
    return logging.getLogger(__name__)


# Configuration de la mise en page Streamlit
def setup_page_config():
    st.set_page_config(layout="wide")
