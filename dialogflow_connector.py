from google.cloud import dialogflowcx_v3beta1 as dialogflowcx

PROJECT_ID = "znt-pilotos-innovacion-poc"
LOCATION = "us-central1"
AGENT_ID = "d9cca605-22e3-4746-9cac-24f3a2a624ac"

def detectar_intent(texto, session_id="123456"):
    client = dialogflowcx.SessionsClient(credentials=credentials)

    session_path = client.session_path(PROJECT_ID, LOCATION, AGENT_ID, session_id)

    text_input = dialogflowcx.TextInput(text=texto)
    query_input = dialogflowcx.QueryInput(text=text_input, language_code="es")

    request = dialogflowcx.DetectIntentRequest(
        session=session_path,
        query_input=query_input,
    )

    response = client.detect_intent(request=request)
    return response.query_result.response_messages[0].text.text[0]