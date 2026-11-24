import importlib
import os
import pickle
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import mock_open, patch
import dotenv
import pytest
import numpy as np


# Prepara un entorno de prueba que permite importar app.rag sin cargar ni inicializar archivos, modelos 
# ni servicios externos reales.
def load_rag_module():

    import faiss
    import sentence_transformers
    from google import genai

    # Creamos un chunk y un índice ficticio para simular los recursos del RAG.
    fake_chunks = [{"text": "Texto de prueba"}]
    fake_index = SimpleNamespace(ntotal=1)

    # Sustituimos temporalmente los recursos reales por simulaciones.
    with (

        # Proporcionamos una API key ficticia durante la importación.
        patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}),

        # Evitamos cargar las variables de entorno del archivo .env.
        patch.object(dotenv, "load_dotenv"),

        # Simulamos que los archivos de datos existen.
        patch.object(Path, "exists", return_value=True),

        # Simulamos la lectura del archivo de chunks.
        patch(
            "builtins.open",
            mock_open(read_data=pickle.dumps(fake_chunks))
        ),

        # Simulamos la lectura del índice FAISS.
        patch.object(faiss, "read_index", return_value=fake_index),

        # Simulamos la inicialización del modelo de embeddings.
        patch.object(
            sentence_transformers,
            "SentenceTransformer", 
            return_value=SimpleNamespace() 
        ),

        # Simulamos la inicialización del modelo de reranking.
        patch.object(
            sentence_transformers,
            "CrossEncoder", 
            return_value=SimpleNamespace() 
        ),

         # Simulamos la creación del cliente de Gemini.
        patch.object(genai, "Client", return_value=object())

    ): # Las sustituciones se desactivan al salir del bloque with.
        
        # Eliminamos posibles importaciones anteriores para cargar el módulo con las simulaciones activas.
        sys.modules.pop("app.config", None)
        sys.modules.pop("app.rag", None)

        try:
            return importlib.import_module("app.rag")
        finally:
            # Limpiamos la caché para que las siguientes pruebas puedan volver a importar el módulo en un entorno limpio.
            sys.modules.pop("app.rag", None)
            sys.modules.pop("app.config", None)


# Comprueba que el prompt incluye la pregunta, el contexto y las instrucciones de respuesta.
def test_build_prompt():

    rag = load_rag_module() 

    prompt = rag.build_prompt( 
        "¿Qué es RAG?", 
        "RAG combina recuperación de información y generación." 
    )

    assert "¿Qué es RAG?" in prompt 

    assert "RAG combina recuperación de información y generación." in prompt 

    assert "Sorry, I can't help you with that." in prompt 


# Comprueba que se rechazan preguntas vacías.
def test_ask_question_rejects_empty_question():
    rag = load_rag_module()
    with pytest.raises(ValueError, match="La pregunta no puede estar vacía."): 
        rag.ask_question("") 


# Comprueba que se rechazan entradas que no son cadenas de texto.
def test_ask_question_rejects_non_string_question():
    rag = load_rag_module()
    with pytest.raises(ValueError, match="La pregunta no puede estar vacía."):
        rag.ask_question(123) 


# Comprueba que el flujo RAG completo devuelve la respuesta generada.
def test_ask_question_success():
    rag = load_rag_module()

    # Simulamos la respuesta y el cliente de Gemini.
    fake_response = SimpleNamespace(text="Respuesta de prueba")  

    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda model, contents: fake_response
        )
    )

    # Sustituimos las dependencias externas para probar el flujo sin servicios reales.
    with (
        
        patch.object( 
            rag.embedding_model,
            "encode", 
            return_value=np.array([[0.1, 0.2]], dtype="float32"), 
            create=True 
        ), 

        patch.object( 
            rag.index,
            "search",
            return_value=(np.array([[0.1]]), np.array([[0]])),
            create=True
        ), 

        patch.object( 
            rag.reranker,
            "predict",
            return_value=[0.9],
            create=True
        ), 

        patch.object(rag, "client", fake_client) 
    ):
        
        respuesta = rag.ask_question("¿Qué es RAG?")

    assert respuesta == "Respuesta de prueba"


# Comprueba que se genera un error cuando FAISS no recupera fragmentos válidos.
def test_ask_question_without_valid_chunks():
    rag = load_rag_module()

    with (
        patch.object(
            rag.embedding_model,
            "encode",
            return_value=np.array([[0.1, 0.2]], dtype="float32"),
            create=True
        ),
        patch.object(
            rag.index,
            "search",
            return_value=(np.array([[float("inf")]]), np.array([[-1]])),
            create=True
        )
    ):
        with pytest.raises(
            ValueError,
            match="FAISS no ha recuperado fragmentos de texto válidos."
        ):
            rag.ask_question("¿Qué es RAG?")


# Comprueba que se genera un error cuando Gemini no devuelve texto.
def test_ask_question_without_gemini_response():
    rag = load_rag_module()

    fake_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda model, contents: SimpleNamespace(text=None)
        )
    )

    with (
        patch.object(
            rag.embedding_model,
            "encode",
            return_value=np.array([[0.1, 0.2]], dtype="float32"),
            create=True
        ),
        patch.object(
            rag.index,
            "search",
            return_value=(np.array([[0.1]]), np.array([[0]])),
            create=True
        ),
        patch.object(
            rag.reranker,
            "predict",
            return_value=[0.9],
            create=True
        ),
        patch.object(rag, "client", fake_client)
    ):
        with pytest.raises(
            ValueError,
            match="Gemini no ha devuelto una respuesta válida."
        ):
            rag.ask_question("¿Qué es RAG?")