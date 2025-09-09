import streamlit as st
import json
from google.oauth2 import service_account
from google.cloud import dialogflowcx_v3beta1 as dialogflowcx

# ================================
# 🔹 Configuración
# ================================
# Cargar credenciales desde Streamlit Secrets
credenciales_json = st.secrets["general"]["GOOGLE_APPLICATION_CREDENTIALS_JSON"]
info = json.loads(credenciales_json)

# Crear credenciales y cliente de Dialogflow CX
credentials = service_account.Credentials.from_service_account_info(info)
client = dialogflowcx.SessionsClient(credentials=credentials)

# ID de tu agente (lo sacaste de la URL del simulador de Dialogflow CX)
PROJECT_ID = "znt-pilotos-innovacion-poc"
AGENT_ID = "d9cca605-22e3-4746-9cac-24f3a2a624ac"
LOCATION = "us-central1"

# ================================
# 🔹 Interfaz Streamlit
# ================================
st.set_page_config(page_title="Chatbot Dialogflow CX", page_icon="🤖")
st.title("🤖 Chatbot con Dialogflow CX (Español)")

# Guardar historial en la sesión
if "messages" not in st.session_state:
    st.session_state.messages = []

# Mostrar historial
for msg in st.session_state.messages:
    st.write(msg)

# Input del usuario
texto_usuario = st.text_input("Escribe tu mensaje:")

if texto_usuario:
    # Guardar mensaje del usuario
    st.session_state.messages.append(f"🧑 Tú: {texto_usuario}")

    # ================================
    # 🔹 Enviar a Dialogflow CX
    # ================================
    session = f"projects/{PROJECT_ID}/locations/{LOCATION}/agents/{AGENT_ID}/sessions/123456"

    query_input = dialogflowcx.QueryInput(
        text=dialogflowcx.TextInput(text=texto_usuario),
        language_code="es"
    )

    response = client.detect_intent(
        session=session,
        query_input=query_input
    )

    # Obtener texto de la respuesta del bot
    if response.query_result.response_messages:
        respuesta_bot = " ".join(
            [msg.text.text[0] for msg in response.query_result.response_messages if msg.text.text]
        )
    else:
        respuesta_bot = "(sin respuesta)"

    # Guardar y mostrar respuesta del bot
    st.session_state.messages.append(f"🤖 Bot: {respuesta_bot}")
    st.write(f"🤖 Bot: {respuesta_bot}")
