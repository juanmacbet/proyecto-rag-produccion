import json
import os
import time
from datetime import datetime
from pathlib import Path
import asyncio

from app.rag import ask_question
from evaluation.config import (
    REDUCED_ANSWERABLE,
    REDUCED_UNANSWERABLE,
    WIDE_ANSWERABLE,
    WIDE_UNANSWERABLE,
    DATASET_PATH,
    EVALUATION_DELAY,
)
from evaluation.metrics import initialize_metrics

from ragas.dataset_schema import SingleTurnSample

from app.config import GEMINI_API_KEY



# Directorio donde se guardarán los resultados
RESULTS_DIR = Path(__file__).parent / "results"

# Genera el nombre del archivo de resultados.
def generate_output_path(mode):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"evaluation_{mode}_{timestamp}.json"

    return RESULTS_DIR / filename


# Carga el dataset de preguntas de evaluación.
def load_evaluation_dataset():
    
    dataset_path = Path(DATASET_PATH)

    if not dataset_path.is_absolute():
        dataset_path = Path(__file__).resolve().parent.parent / dataset_path

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"No se ha encontrado el dataset: {dataset_path}"
        )

    with open(dataset_path, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list):
        raise ValueError("El dataset debe contener una lista de preguntas.")

    return dataset


# Selecciona y valida las preguntas de evaluación.
def select_questions(dataset, mode="reduced"):
    
    if mode == "reduced":
        answerable_ids = REDUCED_ANSWERABLE
        unanswerable_ids = REDUCED_UNANSWERABLE

    elif mode == "wide":
        answerable_ids = WIDE_ANSWERABLE
        unanswerable_ids = WIDE_UNANSWERABLE

    else:
        raise ValueError(
            "Modalidad no válida. Utiliza 'reduced' o 'wide'."
        )

    if not answerable_ids:
        raise ValueError(
            f"No hay identificadores de preguntas answerable en {mode}."
        )

    if not unanswerable_ids:
        raise ValueError(
            f"No hay identificadores de preguntas unanswerable en {mode}."
        )

    if len(answerable_ids) != len(set(answerable_ids)):
        raise ValueError("Hay identificadores answerable duplicados.")

    if len(unanswerable_ids) != len(set(unanswerable_ids)):
        raise ValueError("Hay identificadores unanswerable duplicados.")

    if set(answerable_ids) & set(unanswerable_ids):
        raise ValueError(
            "Un identificador no puede pertenecer a ambas categorías."
        )

    questions_by_id = {
        question["question_id"]: question
        for question in dataset
    }

    selected_ids = set(answerable_ids + unanswerable_ids)
    missing_ids = selected_ids - questions_by_id.keys()

    if missing_ids:
        raise ValueError(
            f"No se encuentran estos identificadores en el dataset: "
            f"{sorted(missing_ids)}"
        )

    answerable_questions = [
        questions_by_id[question_id]
        for question_id in answerable_ids
    ]

    unanswerable_questions = [
        questions_by_id[question_id]
        for question_id in unanswerable_ids
    ]

    for question in answerable_questions:
        if question.get("answerable") is not True:
            raise ValueError(
                f"La pregunta {question['question_id']} no está marcada como answerable en el dataset."
            )

    for question in unanswerable_questions:
        if question.get("answerable") is not False:
            raise ValueError(
                f"La pregunta {question['question_id']} no está marcada como unanswerable en el dataset."
            )

    return answerable_questions, unanswerable_questions


# Ejecuta el RAG y recoge la respuesta y los contextos.
def process_question(question):

    result = ask_question(
        question["user_input"],
        return_contexts=True,
    )

    response = result["response"]
    retrieved_contexts = result["retrieved_contexts"]

    if not isinstance(response, str) or not response.strip():
        raise ValueError(
            f"El RAG no ha devuelto una respuesta válida para "
            f"la pregunta {question['question_id']}."
        )

    if not retrieved_contexts:
        raise ValueError(
            f"No se han recuperado contextos para la pregunta "
            f"{question['question_id']}."
        )

    return {
        "question_id": question["question_id"],
        "user_input": question["user_input"],
        "reference": question["reference"],
        "response": response,
        "retrieved_contexts": retrieved_contexts,
        "answerable": question["answerable"],
    }


# Evalúa una pregunta utilizando las métricas de su categoría.
async def evaluate_question(question, metrics):
    
    result = process_question(question)

    if result["answerable"]:
        scores = {
            "faithfulness": await metrics["faithfulness"].ascore(
                user_input=result["user_input"],
                response=result["response"],
                retrieved_contexts=result["retrieved_contexts"],
            ),
            "answer_correctness": await metrics["answer_correctness"].ascore(
                user_input=result["user_input"],
                response=result["response"],
                reference=result["reference"],
            ),
            "context_precision": await metrics["context_precision"].ascore(
                user_input=result["user_input"],
                reference=result["reference"],
                retrieved_contexts=result["retrieved_contexts"],
            ),
            "context_recall": await metrics["context_recall"].ascore(
                user_input=result["user_input"],
                reference=result["reference"],
                retrieved_contexts=result["retrieved_contexts"],
            ),
        }

    else:
        sample = SingleTurnSample(
            user_input=result["user_input"],
            response=result["response"],
            reference=result["reference"],
        )

        score = await metrics[
            "non_answer_compliance"
        ].single_turn_ascore(sample)

        scores = {
            "non_answer_compliance": score,
        }

    result["scores"] = {
        name: float(score)
        for name, score in scores.items()
    }

    return result


# Guarda los resultados de las preguntas evaluadas en JSON.
def save_results(results, output_path):
    
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=4,
        )

# Carga los resultados de una evaluación anterior.
def load_previous_results(output_path):

    if not output_path.exists():
        raise FileNotFoundError(
            f"No se encuentra el archivo de resultados: {output_path}"
        )

    with open(output_path, "r", encoding="utf-8") as file:
        results = json.load(file)

    if not isinstance(results, dict):
        raise ValueError(
            "El archivo de resultados debe contener un diccionario."
        )

    return results


# Ejecuta y guarda progresivamente una evaluación.
async def run_evaluation(
    answerable_questions,
    unanswerable_questions,
    metrics,
    mode,
    resume=False,
    filename=None,
): 
    
    # Cargar una evaluación existente
    if resume:
        if not filename:
            raise ValueError(
                "Debes indicar el nombre del archivo que quieres reanudar."
            )

        output_path = RESULTS_DIR / filename

        if not output_path.exists():
            raise FileNotFoundError(
                f"No se encuentra el archivo de evaluación: {output_path}"
            )

        results = load_previous_results(output_path)

        if (
            not isinstance(results, dict)
            or "answerable" not in results
            or "unanswerable" not in results
            or not isinstance(results["answerable"], list)
            or not isinstance(results["unanswerable"], list)
        ):
            raise ValueError(
                "El archivo de evaluación no tiene una estructura válida."
            )

        # Recuperar los identificadores ya evaluados.
        evaluated_answerable_ids = {
            result["question_id"]
            for result in results["answerable"]
        }

        evaluated_unanswerable_ids = {
            result["question_id"]
            for result in results["unanswerable"]
        }

        if len(evaluated_answerable_ids) != len(results["answerable"]):
            raise ValueError("Hay preguntas answerable duplicadas en el archivo.")

        if len(evaluated_unanswerable_ids) != len(results["unanswerable"]):
            raise ValueError("Hay preguntas unanswerable duplicadas en el archivo.")

        # Comprobar que los resultados pertenecen a las preguntas seleccionadas.
        selected_answerable_ids = {
            question["question_id"]
            for question in answerable_questions
        }

        selected_unanswerable_ids = {
            question["question_id"]
            for question in unanswerable_questions
        }

        if not evaluated_answerable_ids.issubset(selected_answerable_ids):
            raise ValueError(
                "El archivo contiene preguntas answerable que no pertenecen a la selección actual."
            )

        if not evaluated_unanswerable_ids.issubset(selected_unanswerable_ids):
            raise ValueError(
                "El archivo contiene preguntas unanswerable que no pertenecen a la selección actual."
            )

    # Crear una nueva
    else:
        output_path = generate_output_path(mode)

        results = {
            "answerable": [],
            "unanswerable": [],
        }

        evaluated_answerable_ids = set()
        evaluated_unanswerable_ids = set()

    print(f"Archivo de resultados: {output_path}")


    # Calcular las preguntas pendientes de cada categoría.
    pending_answerable = [
        question
        for question in answerable_questions
        if question["question_id"] not in evaluated_answerable_ids
    ]

    pending_unanswerable = [
        question
        for question in unanswerable_questions
        if question["question_id"] not in evaluated_unanswerable_ids
    ]

    total_pending = len(pending_answerable) + len(pending_unanswerable)

    print(
        f"Preguntas ya evaluadas: "
        f"{len(evaluated_answerable_ids) + len(evaluated_unanswerable_ids)}"
    )
    print(f"Preguntas pendientes: {total_pending}")

    # Evaluar primero las respondibles y después las no respondibles.
    position = 0

    for category, questions in [
        ("answerable", pending_answerable),
        ("unanswerable", pending_unanswerable),
    ]:

        for question in questions:

            position += 1
            question_id = question["question_id"]

            print(
                f"Evaluando pregunta {question_id} "
                f"({position}/{total_pending})..."
            )

            try:
                result = await evaluate_question(question, metrics)

            except Exception as e:
                error_message = str(e)

                if "429" in error_message or "RESOURCE_EXHAUSTED" in error_message:
                    if output_path.exists():
                        recovery_message = (
                            f"Puedes reanudarla utilizando el archivo: {output_path.name}"
                        )
                    else:
                        recovery_message = (
                            "No se ha completado ninguna pregunta. "
                            "Puedes volver a iniciarla con resume=False."
                        )

                    raise RuntimeError(
                        "Se ha alcanzado el límite de uso de Gemini. "
                        "La evaluación se ha detenido. "
                        f"{recovery_message}"
                    ) from e

                elif "503" in error_message or "UNAVAILABLE" in error_message:
                    if output_path.exists():
                        recovery_message = (
                            f"Puedes reanudarla utilizando el archivo: {output_path.name}"
                        )
                    else:
                        recovery_message = (
                            "No se ha completado ninguna pregunta. "
                            "Puedes volver a iniciarla con resume=False."
                        )

                    raise RuntimeError(
                        "Gemini no está disponible temporalmente (error 503). "
                        "La evaluación se ha detenido. "
                        f"{recovery_message}"
                    ) from e

                else:
                    raise

            results[category].append(result)
            save_results(results, output_path)

            if position < total_pending:
                await asyncio.sleep(EVALUATION_DELAY)

    print(f"Evaluación finalizada. Resultados guardados en: {output_path}")

    return results

    
# Inicializa las métricas y ejecuta la evaluación.
async def main():
    metrics = initialize_metrics(GEMINI_API_KEY)

    dataset = load_evaluation_dataset()

    mode = "reduced"  # Cambiar a "wide" para la evaluación amplia.

    answerable_questions, unanswerable_questions = select_questions(
        dataset,
        mode=mode,
    )

    # Para reanudar: resume=True y filename="nombre_del_archivo.json". 
    # Para empezar de cero: resume=False y filename = None.
    resume = True
    filename = "evaluation_reduced_20261125_202812.json"

    await run_evaluation(
        answerable_questions,
        unanswerable_questions,
        metrics,
        mode=mode,
        resume=resume,
        filename=filename,
    )


if __name__ == "__main__":
    asyncio.run(main())