import pytest
from pydantic import ValidationError

from app.models import QuestionRequest

# Comprueba que se acepta una pregunta válida.
def test_valid_question():
    request = QuestionRequest(question="¿Qué es RAG?") 
    assert request.question == "¿Qué es RAG?" 

# Comprueba que se rechaza una pregunta vacía.
def test_empty_question():
    with pytest.raises(ValidationError): 
        QuestionRequest(question="") 

# Comprueba que se rechazan preguntas que superan los 400 caracteres.
def test_question_exceeds_max_length():
    with pytest.raises(ValidationError):
        QuestionRequest(question="a" * 401)

# Comprueba que se acepta una pregunta con exactamente 400 caracteres.
def test_question_at_max_length():
    request = QuestionRequest(question="a" * 400)
    assert len(request.question) == 400