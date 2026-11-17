from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=400,
        description="Pregunta que realizará el usuario al sistema RAG"
    )
