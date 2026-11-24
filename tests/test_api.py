import sys
import importlib
from types import ModuleType
from unittest.mock import patch

import app
from fastapi.testclient import TestClient

# Utilizamos TestClient para probar los endpoints sin iniciar un servidor HTTP.

# Creamos un módulo RAG ficticio para evitar cargar modelos, archivos FAISS o conectarnos a Gemini.
fake_rag = ModuleType("app.rag")

# Simulamos ask_question() para devolver una respuesta controlada durante las pruebas.
fake_rag.ask_question = lambda pregunta: "Respuesta de prueba"

# Registramos el módulo ficticio para que Python lo utilice en lugar del módulo RAG real.
sys.modules["app.rag"] = fake_rag

# Asociamos el módulo ficticio al paquete app.
app.rag = fake_rag

# Recargamos app.main para que utilice el módulo RAG ficticio.
sys.modules.pop("app.main", None) 
main_module = importlib.import_module("app.main") 

# Creamos el cliente de pruebas a partir de la aplicación FastAPI.
client = TestClient(main_module.app)

# Comprueba que el endpoint /health devuelve el estado correcto de la API.
def test_health_endpoint():
    response = client.get("/health") 

    assert response.status_code == 200 

    assert response.json() == {
        "status": "ok",
        "service": "RAG API"
    }

# Comprueba que /ask devuelve correctamente la pregunta y la respuesta generada.
def test_ask_endpoint_success():
    response = client.post(
        "/ask",
        json={"question": "¿Qué es RAG?"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "question": "¿Qué es RAG?",
        "answer": "Respuesta de prueba"
    }


# Comprueba que /ask devuelve un error 400 cuando se produce un ValueError.
def test_ask_endpoint_value_error():
    
    with patch(
        "app.main.ask_question",
        side_effect=ValueError("La pregunta no puede estar vacía.")
    ):
        response = client.post(
            "/ask",
            json={"question": "¿Qué es RAG?"}
        )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "La pregunta no puede estar vacía."
    }


# Comprueba que /ask devuelve un error 500 ante un error interno inesperado.
def test_ask_endpoint_internal_error():
    with patch(
        "app.main.ask_question",
        side_effect=RuntimeError("Error interno de prueba.")
    ):
        response = client.post(
            "/ask",
            json={"question": "¿Qué es RAG?"}
        )

    assert response.status_code == 500
    assert response.json() == {
        "detail": "An internal error occurred while processing the question."
    }


# Comprueba que /ask devuelve un error 422 cuando la pregunta no cumple la validación.
def test_ask_endpoint_invalid_question():
    response = client.post(
        "/ask",
        json={"question": ""}
    )

    assert response.status_code == 422