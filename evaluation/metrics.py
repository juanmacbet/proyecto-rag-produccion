import instructor
from google import genai

from ragas.llms.base import InstructorLLM, InstructorModelArgs
from ragas.embeddings import GoogleEmbeddings
from ragas.metrics.collections import (
    Faithfulness,
    AnswerCorrectness,
    ContextPrecision,
    ContextRecall,
)
from ragas.metrics import AspectCritic


# Modelos utilizados para la evaluación
MODEL_RAGAS_ID = "gemini-3.5-flash-lite"
MODEL_EMBEDDINGS_RAGAS_ID = "gemini-embedding-001"


# Inicializa Gemini y las métricas de evaluación RAGAS.
def initialize_metrics(api_key: str):
    
    client = genai.Client(api_key=api_key)

    async_judge_client = instructor.from_genai(
        client,
        use_async=True,
    )

    judge_llm = InstructorLLM(
        client=async_judge_client,
        model=MODEL_RAGAS_ID,
        provider="google",
        model_args=InstructorModelArgs(),
    )

    judge_embeddings = GoogleEmbeddings(
        client=client,
        model=MODEL_EMBEDDINGS_RAGAS_ID,
    )

    metrics = {
        "faithfulness": Faithfulness(llm=judge_llm),
        "answer_correctness": AnswerCorrectness(
            llm=judge_llm,
            embeddings=judge_embeddings,
        ),
        "context_precision": ContextPrecision(llm=judge_llm),
        "context_recall": ContextRecall(llm=judge_llm),
        "non_answer_compliance": AspectCritic(
            name="Non-Answer Compliance",
            definition=(
                "Return 1 if both reference and response appropriately "
                "decline to provide an answer on the same grounds. "
                "Return 0 if the response provides an answer when "
                "the reference declines to answer."
            ),
            llm=judge_llm,
        ),
    }

    return metrics
