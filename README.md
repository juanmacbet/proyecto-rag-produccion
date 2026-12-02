# AI Engineering | Production-Oriented AI Systems

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Framework-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker&logoColor=white)
![RAGAS](https://img.shields.io/badge/RAGAS-Evaluation-purple)
![Tests](https://img.shields.io/github/actions/workflow/status/juanmacbet/proyecto-rag-produccion/tests.yml?branch=main&label=tests&logo=githubactions&logoColor=white)


Proyecto de ingeniería de IA enfocado en llevar un sistema RAG más allá de su desarrollo inicial, incorporando prácticas de ingeniería orientadas a su preparación para un entorno de producción.

El proyecto abarca despliegue, testing automatizado, evaluación de calidad, monitorización, pruebas de rendimiento y diagnóstico de incidencias.

---

## Overview

Este proyecto desarrolla un sistema RAG orientado a producción, diseñado para responder preguntas a partir de una base de conocimiento mediante recuperación semántica y generación de respuestas con modelos de lenguaje.

La aplicación expone sus funcionalidades mediante una API desarrollada con FastAPI. El sistema utiliza embeddings para representar la información, FAISS para realizar la búsqueda vectorial y Gemini para generar respuestas a partir del contexto recuperado.

La solución integra estos componentes con herramientas y prácticas de ingeniería orientadas al despliegue, mantenimiento, evaluación y monitorización de sistemas de IA.

---

## Architecture

![Arquitectura](images/diagrama_arquitectura.png)

---

## RAG System & API

La lógica de la aplicación está organizada en módulos que separan la gestión de las peticiones, el procesamiento RAG, los modelos de datos y la configuración del sistema.

Esta organización facilita el mantenimiento del código y la separación de responsabilidades entre los distintos componentes de la aplicación.

Para más detalles sobre la estructura del código y la implementación, consulta la [documentación del sistema RAG con FastAPI](documentacion/doc_sistema_rag_fastapi.md).

---

## Docker & Deployment

El sistema se despliega mediante Docker Compose, utilizando contenedores independientes para ejecutar la API y los distintos servicios que componen su infraestructura.

Esta configuración permite levantar el entorno de forma reproducible, gestionar los servicios de manera conjunta y facilitar el despliegue y mantenimiento de la aplicación.

La infraestructura incluye Prometheus para la recopilación de métricas, Grafana para su visualización y cAdvisor para la monitorización de los contenedores.

![Docker](images/docker_compose_contenedores.png)

Para más detalles sobre la construcción de imágenes, configuración y despliegue, consulta la [documentación de Docker](documentacion/doc_docker_construccion_despliegue.md).

---

## Testing & CI

El proyecto incorpora una suite de pruebas automatizadas con Pytest para validar el comportamiento de los distintos componentes del sistema y detectar posibles regresiones.

La integración continua se gestiona mediante GitHub Actions, ejecutando automáticamente las pruebas en el flujo de trabajo definido para el repositorio.

![CI](images/github_actions_success.png)

Para más detalles sobre la estrategia de testing y la configuración del pipeline de CI, consulta la [documentación de Testing & CI](documentacion/doc_sistema_testing_ci.md).

---

## RAG Evaluation

El proyecto incorpora un sistema de evaluación basado en RAGAS para analizar la calidad de las respuestas generadas y el contexto recuperado por el sistema.

La evaluación utiliza métricas específicas para estudiar aspectos como la fidelidad de las respuestas, la relevancia y recuperación del contexto, y la corrección de las respuestas generadas. También contempla preguntas sin respuesta disponible en la base de conocimiento, permitiendo analizar el comportamiento del sistema ante información insuficiente.

![Evaluación](images/evaluacion_ragas.png)

Para más detalles sobre la metodología y las métricas, consulta la [documentación del sistema de evaluación](documentacion/doc_sistema_evaluacion_rag.md) y el [análisis de métricas y resultados](evaluation/analisis_metricas_rag.md).

---

## Monitoring & Observability

El proyecto incorpora un sistema de monitorización basado en Prometheus, Grafana y cAdvisor para supervisar el comportamiento de la aplicación y los recursos de la infraestructura.

Prometheus recopila métricas de la API y de los contenedores, cAdvisor proporciona información sobre el uso de recursos y Grafana permite visualizar estos datos mediante dashboards.

Esta integración facilita el seguimiento del estado del sistema, la identificación de anomalías y el análisis de su comportamiento durante la ejecución.

![Monitorización](images/grafana_monitorizacion.png)

Para más detalles, consulta la [documentación del sistema de monitorización y observabilidad](documentacion/doc_monitorizacion_observabilidad.md).

---

## Performance & Troubleshooting

El proyecto incorpora pruebas de rendimiento con Locust para analizar el comportamiento de la API bajo diferentes escenarios de carga, evaluando aspectos como los tiempos de respuesta y la estabilidad de los endpoints.

![Locust](images/locust_health.png)

Además, se ha desarrollado un proceso de diagnóstico de incidencias para identificar problemas, analizar sus posibles causas y documentar las soluciones aplicadas.

Para más detalles, consulta la [documentación de pruebas de rendimiento](documentacion/doc_locust_pruebas_rendimiento.md) y la [documentación de diagnóstico de incidencias](documentacion/diagnostico_incidencias.md).

---

## Tech Stack

- **Python** → Lenguaje principal utilizado para el desarrollo del proyecto.
- **FastAPI** → Framework utilizado para desarrollar la API y exponer las funcionalidades del sistema RAG.
- **Sentence Transformers** → Generación de embeddings para la recuperación semántica y utilización de modelos CrossEncoder para el reranking de los fragmentos recuperados.
- **FAISS** → Almacenamiento y búsqueda eficiente de vectores mediante similitud semántica.
- **Google Gemini API** → Modelo generativo utilizado para elaborar respuestas a partir del contexto recuperado.
- **RAGAS** → Framework de evaluación del sistema RAG mediante métricas de recuperación, fidelidad y corrección de respuestas.
- **Pytest** → Framework utilizado para desarrollar y ejecutar pruebas automatizadas.
- **Docker & Docker Compose** → Contenerización y orquestación de los servicios que componen la infraestructura.
- **Prometheus** → Recopilación y almacenamiento de métricas del sistema.
- **Grafana** → Visualización de métricas mediante dashboards.
- **cAdvisor** → Monitorización del uso de recursos de los contenedores Docker.
- **Locust** → Herramienta utilizada para realizar pruebas de rendimiento y carga sobre la API.
- **GitHub Actions** → Automatización del flujo de integración continua y ejecución de pruebas.

---

## Getting Started

Requisitos previos: Es necesario tener Docker y Docker Compose instalados y en ejecución en el equipo.

Para ejecutar el proyecto en local, sigue estos pasos:

1. Clonar este repositorio:

```bash
git clone https://github.com/juanmacbet/proyecto-rag-produccion.git
```

2. Entrar en la carpeta del proyecto.
3. Crear un archivo .env en la raíz del proyecto siguiendo el formato de `.env.example` e incluir la API key de Gemini.
4. Construir y levantar los servicios ejecutando desde la raíz del proyecto:

```bash
docker compose up --build -d
```

5. Comprobar que los contenedores están en ejecución:

```bash
docker compose ps
```

6. Verificar que la API está operativa accediendo a `http://localhost:8000/health` y comprobando que devuelve un código HTTP 200 y el estado `ok`.

7. Acceder a `http://localhost:8000/docs` para abrir la documentación interactiva de FastAPI. Desde el endpoint `/ask`, enviar una petición POST con una pregunta y comprobar que la API devuelve un código HTTP 200 junto con la pregunta y la respuesta generada.

![http200_ask](images/endpoint_ask_api_response.png)

---

## Autor  

- **Juan Manuel Cano Betancourt**
- [GitHub](https://github.com/juanmacbet)
- [LinkedIn](https://www.linkedin.com/in/juan-manuel-cano-betancourt-1887401b7/)
- [Email](mailto:juanmacanobetancourt@gmail.com)

