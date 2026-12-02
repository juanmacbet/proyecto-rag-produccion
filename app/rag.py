import pickle

import faiss
import numpy as np

from google import genai
from sentence_transformers import SentenceTransformer, CrossEncoder

from app.config import (
    GEMINI_API_KEY,
    EMBEDDING_MODEL_ID,
    RERANKER_MODEL_ID,
    MODEL_RAG_ID,
    RETRIEVAL_K,
    FINAL_K,
    CHUNKS_PATH,
    FAISS_INDEX_PATH,
)

from time import perf_counter
from app.logging_config import log_event



# 1. CARGAR CHUNKS E INDICE FAISS
# ==========================================

if not CHUNKS_PATH.exists():
    raise FileNotFoundError(
        f"No se ha encontrado el archivo: {CHUNKS_PATH}"
    )

if not FAISS_INDEX_PATH.exists():
    raise FileNotFoundError(
        f"No se ha encontrado el archivo: {FAISS_INDEX_PATH}"
    )

with open(CHUNKS_PATH, "rb") as f:
    chunks_data = pickle.load(f)

index = faiss.read_index(str(FAISS_INDEX_PATH))

if not isinstance(chunks_data, list):
    raise ValueError("chunks.pkl debe contener una lista de fragmentos.")

if index.ntotal == 0:
    raise ValueError("El índice FAISS está vacío.")

if not chunks_data:
    raise ValueError("No se han encontrado fragmentos en chunks.pkl.")

print(f"Chunks cargados: {len(chunks_data)}")
print(f"Vectores cargados en FAISS: {index.ntotal}")


# 2. INICIALIZAR MODELOS
# ==========================================

embedding_model = SentenceTransformer(EMBEDDING_MODEL_ID)

reranker = CrossEncoder(RERANKER_MODEL_ID)

client = genai.Client(api_key=GEMINI_API_KEY)


# 3. CONSTRUIR EL PROMPT
# ==========================================

def build_prompt(pregunta, contexto):

    return f"""
Use only the information contained in the context to answer the question.

If the context does not contain enough information to answer the question,
answer exactly:
Sorry, I can't help you with that.

Context:
{contexto}

Question:
{pregunta}
"""

# 4. EJECUTAR EL RAG
# ==========================================

def ask_question(pregunta, return_contexts=False):

    if not isinstance(pregunta, str) or not pregunta.strip():
        raise ValueError("La pregunta no puede estar vacía.")

    pregunta = pregunta.strip()

    # 4.1. Generar embedding de la pregunta
    # --------------------------------------

    start_retrieval = perf_counter()

    pregunta_embedding = embedding_model.encode(
        [pregunta]
    ).astype("float32")

    # 4.2. Recuperación mediante FAISS
    # --------------------------------------

    k = min(RETRIEVAL_K, index.ntotal)

    distancias, indices = index.search(
        pregunta_embedding,
        k
    )

    candidatos = []

    for i in indices[0]:
        if 0 <= i < len(chunks_data):
            chunk = chunks_data[i]

            if isinstance(chunk, dict):
                texto = chunk.get("text")

                if isinstance(texto, str) and texto.strip():
                    candidatos.append(chunk)

    if not candidatos:
        raise ValueError(
            "FAISS no ha recuperado fragmentos de texto válidos."
        )

    # 4.3. Reranking mediante CrossEncoder
    # --------------------------------------

    pairs = [
        (pregunta, chunk["text"])
        for chunk in candidatos
    ]

    scores = reranker.predict(pairs)

    ranked = sorted(
        zip(scores, candidatos),
        key=lambda item: float(item[0]),
        reverse=True
    )

    top_chunks = [
        chunk for score, chunk in ranked[:FINAL_K]
    ]

    retrieval_time = round(
        perf_counter() - start_retrieval, 3
    )

    log_event(
        "rag_timing",
        stage="retrieval",
        duration_seconds=retrieval_time
    )

    # 4.4. Construir contexto
    # --------------------------------------

    contexto = "\n\n".join(
        chunk["text"] for chunk in top_chunks
    )

    if not contexto.strip():
        raise ValueError(
            "Los fragmentos recuperados no contienen texto válido."
        )

    # 4.5. Construir prompt
    # --------------------------------------

    prompt = build_prompt(pregunta, contexto)

    # 4.6. Consultar Gemini
    # --------------------------------------

    start_generation = perf_counter()

    response = client.models.generate_content(
        model=MODEL_RAG_ID,
        contents=prompt
    )

    generation_time = round(
        perf_counter() - start_generation, 3
    )

    log_event(
        "rag_timing",
        stage="generation",
        duration_seconds=generation_time
    )

    if not response.text:
        raise ValueError(
            "Gemini no ha devuelto una respuesta válida."
        )

    if return_contexts:
        return {
            "response": response.text,
            "retrieved_contexts": [
                chunk["text"] for chunk in top_chunks
            ]
        }

    return response.text
