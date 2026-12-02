import json
import statistics
import sys
from pathlib import Path

RESULTS_DIR = Path(__file__).parent / "results"

# Archivo por defecto, también se puede indicar otro al ejecutar el script, ej: evaluation_reduced_20261125_202812.json
DEFAULT_FILE = "evaluation_all_questions.json"

# Carga los resultados de una evaluación.
def load_results(filename):
    file_path = RESULTS_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        results = json.load(file)

    return results["answerable"] + results["unanswerable"]


# Imprime el resumen estadístico de las preguntas respondibles.
def print_answerable_metrics(results):
    metrics = [
        "faithfulness",
        "answer_correctness",
        "context_precision",
        "context_recall",
    ]

    print("\n" + "=" * 70)
    print("RESULTADOS: PREGUNTAS RESPONDIBLES")
    print("=" * 70)

    print(
        f"{'Métrica':<25}"
        f"{'Count':>8}"
        f"{'Mean':>10}"
        f"{'Median':>10}"
        f"{'Std':>10}"
        f"{'Min':>8}"
        f"{'Max':>8}"
    )

    answerable = [
        result for result in results
        if result["answerable"] is True
    ]

    for metric in metrics:
        values = [
            result["scores"][metric]
            for result in answerable
            if metric in result["scores"]
        ]

        if not values:
            continue

        std = statistics.stdev(values) if len(values) > 1 else 0.0

        print(
            f"{metric:<25}"
            f"{len(values):>8}"
            f"{statistics.mean(values):>10.3f}"
            f"{statistics.median(values):>10.3f}"
            f"{std:>10.3f}"
            f"{min(values):>8.3f}"
            f"{max(values):>8.3f}"
        )


# Imprime el resumen de cumplimiento de abstención.
def print_unanswerable_metrics(results):
    unanswerable = [
        result for result in results
        if result["answerable"] is False
    ]

    compliance = [
        result["scores"]["non_answer_compliance"]
        for result in unanswerable
        if "non_answer_compliance" in result["scores"]
    ]

    if not compliance:
        return

    correct = sum(score == 1 for score in compliance)
    incorrect = sum(score == 0 for score in compliance)

    print("\n" + "=" * 70)
    print("RESULTADOS: PREGUNTAS NO RESPONDIBLES")
    print("=" * 70)

    print(f"Preguntas evaluadas:       {len(compliance)}")
    print(f"Cumplimiento medio:        {statistics.mean(compliance):.2%}")
    print(f"Abstenciones correctas:    {correct}")
    print(f"Abstenciones incorrectas:  {incorrect}")

    print("\n\n")


def main():
    filename = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FILE

    results = load_results(filename)

    print("\n\n")
    print(f"Archivo analizado: {filename}")
    print(f"Total de preguntas: {len(results)}")

    print_answerable_metrics(results)
    print_unanswerable_metrics(results)


if __name__ == "__main__":
    main()
