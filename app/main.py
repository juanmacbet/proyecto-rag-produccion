from collections import deque
from threading import Lock
from time import time

from fastapi import FastAPI, Request, HTTPException
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi.responses import JSONResponse

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.models import QuestionRequest
from app.rag import ask_question
from app.logging_config import log_event



# 1. CREAR APLICACION FASTAPI
# ==========================================

app = FastAPI(
    title="RAG API",
    description="API for a Retrieval-Augmented Generation system",
    version="1.0.0"
)

# ACTIVAR METRICAS PROMETHEUS
Instrumentator().instrument(app).expose(app)

# MIDDLEWARE DE REGISTRO DE SOLICITUDES
@app.middleware("http")
async def log_requests(request: Request, call_next):

    start_time = time()

    response = await call_next(request)

    duration_ms = round((time() - start_time) * 1000, 2)

    log_event(
        "request_completed",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms
    )

    return response

# 2. CONFIGURAR RATE LIMITING
# ==========================================

limiter = Limiter(key_func=get_remote_address)

app.state.limiter = limiter


async def custom_rate_limit_handler(
    request: Request,
    exc: RateLimitExceeded
):
    return JSONResponse(
        status_code=429,
        content={
            "error": "Rate limit exceeded",
            "message": "You can only make 3 requests per minute."
        }
    )


app.add_exception_handler(
    RateLimitExceeded,
    custom_rate_limit_handler
)


# 3. LIMITE GLOBAL DE SOLICITUDES
# ==========================================

global_requests = deque()
GLOBAL_LIMIT = 12

global_lock = Lock()


def check_global_limit():

    with global_lock:

        now = time()

        while global_requests and now - global_requests[0] >= 60:
            global_requests.popleft()

        if len(global_requests) >= GLOBAL_LIMIT:
            raise HTTPException(
                status_code=429,
                detail={
                    "error": "Global rate limit exceeded",
                    "message": "The API has reached its global limit of 12 requests per minute."
                }
            )

        global_requests.append(now)


# 4. ENDPOINT HEALTH
# ==========================================

@app.get("/health")
def health_check():

    return {
        "status": "ok",
        "service": "RAG API"
    }

# 5. ENDPOINT ASK
# ==========================================

@app.post("/ask")
@limiter.limit("3/minute")
def ask(request: Request, body: QuestionRequest):

    check_global_limit()

    try:

        respuesta = ask_question(body.question)

        return {
            "question": body.question,
            "answer": respuesta
        }

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:

        log_event(
            "request_error",
            endpoint="/ask",
            error=str(e)
        )

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing the question."
        )
