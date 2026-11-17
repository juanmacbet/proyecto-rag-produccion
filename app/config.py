import os
from pathlib import Path
from dotenv import load_dotenv

# Directorio raíz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Cargar variables de entorno desde .env
load_dotenv(BASE_DIR / ".env")

# Credenciales Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "No se ha encontrado la variable GEMINI_API_KEY. "
        "Comprueba el archivo .env."
    )

# Configuración de modelos
EMBEDDING_MODEL_ID = "all-MiniLM-L6-v2"
RERANKER_MODEL_ID = "cross-encoder/ms-marco-MiniLM-L-6-v2"
MODEL_RAG_ID = "gemini-3.5-flash-lite"

# Parámetros de recuperación
RETRIEVAL_K = 5
FINAL_K = 2

# Rutas de los archivos de datos
DATA_DIR = BASE_DIR / "data"

CHUNKS_PATH = DATA_DIR / "chunks.pkl"
FAISS_INDEX_PATH = DATA_DIR / "faiss.index"
