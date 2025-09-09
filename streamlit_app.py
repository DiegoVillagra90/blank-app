# app.py
import os
import json
import uuid
import streamlit as st
from google.oauth2 import service_account
from google.api_core.client_options import ClientOptions
from google.cloud import dialogflowcx_v3 as dialogflowcx

# ---------------------------------------------------
# Ajusta si fuera necesario (ya viene con tus datos)
PROJECT_ID = "znt-pilotos-innovacion-poc"
LOCATION = "us-central1"
AGENT_ID = "d9cca605-22e3-4746-9cac-24f3a2a624ac"
# ---------------------------------------------------

st.set_page_config(page_title="Chatbot Dialogflow CX", page_icon="🤖")
st.title("🤖 Chatbot Dialogflow CX")

def _get_cred_json_string():
    # 1) si estamos en Streamlit Cloud, usa st.secrets
    try:
        s = st.secrets.get("GOOGLE_APPLICATION_CREDENTIALS_JSON")
        if s:
            return s
    except Exception:
        pass
    # 2) fallback a variable de entorno (puede ser path o el JSON)
    return os.environ.get("GOOGLE_APPLICATION_CREDENTIALS_JSON")

def load_credentials_from_secret_or_env():
    cred = _get_cred_json_string()
    if not cred:
        raise RuntimeError("No se encontraron credenciales. Settea GOOGLE_APPLICATION_CREDENTIALS_JSON (secret en Streamlit o env var).")
    # Si es una ruta a archivo JSON
    if os.path.exists(cred) and cred.endswith(".json"):
        with open(cred, "r") as f:
            info = json.load(f)
    else:
        # cred is expected to be the JSON text
        info = json.loads(cred)
    return service_account.Credentials.from_service_account_info(info)

def init_dialogflow_client():
    credentials = load_credentials_from_secret_or_env()
    api_endpoint = f"{LOCATION}-dialogflow.googleapis.com:443"
    client_options = ClientOptions(api_endpoint=api_endpoint)
    client = dialogflowcx.SessionsClient(credentials=credentials, client_options=client_options)
    return client

# Inicializa cliente una sola vez (guardado en session_state)
if "df_client" not in st.session_state:
    try:
        st.session_state.df_client = init_dialogflow_client()
    except Exception as e:
        st.error(f"No se pudo inicializar Dialogflow CX client: {e}")
        st.stop()

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

def detectar_intent(texto, session_id=None):
    client = st.session_state.df_client
    if session_id is None:
        session_id = str(uuid.uuid4())
    session = client.session_path(PROJECT_ID, LOCATION, AGENT_ID, session_id)
    text_input = dialogflowcx.TextInput(text=texto)
    query_input = dialogflowcx.QueryInput(text=text_input, language_code="es")
    request = dialogflowcx.DetectIntentRequest(session=session, query_input=query_input)
    response = client.detect_intent(request=request)

    # Extraemos los textos de response_messages
    texts = []
    for msg in response.query_result.response_messages:
        if msg.text and msg.text.text:
            texts.extend(msg.text.text)
    if texts:
        return " ".join(texts)

    # fallback
    if response.query_result.fulfillment_text:
        return response.query_result.fulfillment_text

    return "No obtuve respuesta del agente."

# ---------------------------------------------------
# UI simple de chat
if "historial" not in st.session_state:
    st.session_state.historial = []

mensaje = st.chat_input("Escribe tu mensaje en español...")

if mensaje:
    st.session_state.historial.append(("Tú", mensaje))
    try:
        resp = detectar_intent(mensaje, session_id=st.session_state.session_id)
    except Exception as e:
        resp = f"Error llamando Dialogflow CX: {e}"
    st.session_state.historial.append(("Bot", resp))

for emisor, texto in st.session_state.historial:
    with st.chat_message("user" if emisor == "Tú" else "assistant"):
        st.write(texto)
# ---------------------------------------------------
