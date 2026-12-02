# Sistema de evaluación del RAG

## 1. Introducción

El proyecto incorpora un sistema de evaluación automatizada basado en RAGAS, cuyo objetivo es medir la calidad de las respuestas generadas por el sistema RAG y analizar el funcionamiento de su proceso de recuperación de información.

La evaluación utiliza Gemini como modelo evaluador (*LLM-as-a-Judge*) y contempla tanto preguntas respondibles como preguntas no respondibles.

El sistema permite:

- Evaluar la fundamentación y corrección de las respuestas generadas.
- Medir la relevancia y cobertura de los fragmentos recuperados.
- Comprobar si el sistema respeta el criterio de abstención.
- Almacenar los resultados en archivos JSON para su posterior análisis.
- Reanudar evaluaciones interrumpidas sin repetir las preguntas ya completadas.

La evaluación se ejecuta de forma independiente a la API FastAPI y se inicia manualmente cuando se desea analizar el rendimiento del sistema.


## 2. Arquitectura y organización

El sistema de evaluación se encuentra organizado en una carpeta independiente llamada `evaluation/`, separando la lógica de evaluación de la implementación principal del RAG.

### Función de los archivos principales

- **`config.py`:** centraliza la configuración de la evaluación, como los identificadores de las preguntas seleccionadas y el tiempo de espera entre preguntas.

- **`evaluate.py`:** contiene la lógica principal de ejecución. Selecciona las preguntas, obtiene las respuestas del RAG, calcula las métricas y guarda los resultados.

- **`metrics.py`:** inicializa Gemini y configura las métricas de evaluación proporcionadas por RAGAS.

- **`leer_metricas.py`:** permite leer los resultados almacenados y obtener un resumen estadístico de las métricas.

- **`results/`:** almacena los resultados de las evaluaciones en formato JSON para su posterior consulta y análisis.


## 3. Dataset de evaluación

El sistema utiliza un conjunto de datos almacenado en `data/dataset_evaluation.json`, compuesto por 50 preguntas diseñadas para evaluar el comportamiento del sistema RAG.

Cada pregunta contiene los siguientes campos:

- **`question_id`:** identificador único de la pregunta.
- **`user_input`:** pregunta que se envía al sistema RAG.
- **`reference`:** respuesta de referencia utilizada para evaluar la respuesta generada.
- **`answerable`:** indica si la pregunta puede responderse utilizando la información disponible en la base de conocimiento.

El conjunto de datos se divide en dos categorías:

- **Preguntas respondibles:** 40 preguntas para evaluar la calidad de la recuperación y de las respuestas generadas.
- **Preguntas no respondibles:** 10 preguntas para comprobar si el sistema respeta el criterio de abstención.

Esta separación permite aplicar métricas diferentes según el tipo de pregunta y evaluar tanto la capacidad de respuesta como el comportamiento del sistema cuando no dispone de información suficiente.


## 4. Configuración de la evaluación

### Selección de preguntas

En `config.py` se definen los identificadores de las preguntas que se utilizarán en cada evaluación.

El sistema utiliza estos identificadores para localizar las preguntas correspondientes en `dataset_evaluation.json`.


### Modelos utilizados

El sistema utiliza los siguientes modelos:

- **Modelo evaluador:** `gemini-3.5-flash-lite`, encargado de valorar las respuestas mediante RAGAS.
- **Modelo de embeddings:** `gemini-embedding-001`, utilizado en las métricas que requieren comparar semánticamente las respuestas.

### Framework de evaluación

Se utiliza **RAGAS 0.4.3**, que proporciona las métricas necesarias para evaluar tanto las preguntas respondibles como las no respondibles.

### Tiempo de espera

Se establece una pausa de 60 segundos entre preguntas mediante el parámetro `EVALUATION_DELAY`.

Esta espera permite reducir la frecuencia de solicitudes a Gemini y ayudar a gestionar los límites de uso de la API.

### Credenciales

La clave de API de Gemini se obtiene mediante la variable de entorno `GEMINI_API_KEY`, evitando incluir credenciales directamente en los archivos de evaluación.


## 5. Funcionamiento del proceso de evaluación

El proceso de evaluación se ejecuta desde `evaluate.py` y sigue una secuencia de pasos que permite obtener respuestas del sistema RAG, evaluarlas mediante RAGAS y almacenar los resultados.

El flujo general es el siguiente:


### 5.1. Inicialización de modelos y métricas

Al iniciar la evaluación, `evaluate.py` obtiene la clave de API de Gemini y llama a la función `initialize_metrics()`, definida en `metrics.py`.

Esta función realiza las siguientes operaciones:

1. Crea el cliente de Gemini utilizando la clave de API.
2. Configura el cliente asíncrono mediante Instructor.
3. Inicializa el modelo evaluador (`gemini-3.5-flash-lite`).
4. Inicializa el modelo de embeddings (`gemini-embedding-001`).
5. Crea las métricas de RAGAS que se utilizarán durante la evaluación.

Las métricas se inicializan una sola vez y se reutilizan para evaluar todas las preguntas seleccionadas.


### 5.2. Procesamiento de preguntas

Cada pregunta seleccionada se procesa mediante la función `process_question()`, definida en `evaluate.py`.

Esta función realiza las siguientes operaciones:

1. Envía la pregunta al sistema RAG mediante `ask_question()`.
2. Obtiene la respuesta generada por el modelo.
3. Recupera los fragmentos de contexto utilizados para generar la respuesta.
4. Recopila la información necesaria para la evaluación:
   - Identificador de la pregunta.
   - Pregunta original.
   - Respuesta de referencia.
   - Respuesta generada por el sistema.
   - Fragmentos recuperados.
   - Clasificación de la pregunta (respondible o no respondible).

Para obtener los fragmentos recuperados se utiliza el parámetro `return_contexts=True` de `ask_question()`.

De esta forma, la evaluación utiliza las respuestas reales del sistema RAG y no necesita duplicar su lógica de recuperación y generación.


### 5.3. Evaluación de las respuestas con RAGAS

La información obtenida durante el procesamiento de cada pregunta se utiliza para construir una muestra de evaluación (`SingleTurnSample`), que se proporciona a las métricas correspondientes de RAGAS.

Cada métrica recibe los campos que necesita específicamente para realizar su evaluación. 

RAGAS procesa la muestra utilizando el modelo de evaluación configurado y devuelve una puntuación para cada métrica. Estas puntuaciones se convierten a valores numéricos y se agrupan en un diccionario asociado a la pregunta.


### 5.4. Guardado de resultados

Los resultados de la evaluación se almacenan en archivos JSON dentro de `evaluation/results/`.

Cada archivo recibe automáticamente un nombre que incluye el modo de evaluación y una marca temporal, evitando sobrescribir resultados de ejecuciones anteriores.

Cada pregunta completada se guarda junto con toda su información y las métricas calculadas:

- Identificador de la pregunta.
- Pregunta original.
- Respuesta de referencia.
- Respuesta generada.
- Fragmentos recuperados.
- Clasificación de la pregunta.
- Puntuaciones de las métricas correspondientes.

El sistema guarda los resultados después de completar cada pregunta, en lugar de esperar a que finalice toda la evaluación.

De esta manera, si se produce una interrupción, se conserva el progreso alcanzado y no es necesario repetir las preguntas que ya se han evaluado correctamente.


### 5.5. Recuperación de evaluaciones interrumpidas

El sistema incorpora un mecanismo de reanudación que permite continuar una evaluación sin repetir las preguntas que ya se han completado.

Para ello, se puede indicar el nombre del archivo JSON generado en una ejecución anterior.

Al reanudar el proceso, el sistema:

1. Carga los resultados guardados en el archivo indicado.
2. Identifica las preguntas que ya han sido evaluadas.
3. Comprueba cuáles siguen pendientes.
4. Continúa la evaluación únicamente con las preguntas pendientes.
5. Actualiza el mismo archivo después de completar cada nueva pregunta.

Además, se contempla la gestión de errores de cuota o disponibilidad de Gemini (errores HTTP 429 y 503).

Cuando se produce uno de estos errores, la evaluación se interrumpe de forma controlada y se conserva el progreso. Posteriormente, puede reanudarse utilizando el mismo archivo de resultados.


## 6. Ejecución de la evaluación

### 6.1. Instalación de dependencias

Las dependencias necesarias para ejecutar el sistema de evaluación están incluidas en `requirements-dev.txt`, junto con las utilizadas para testing.

Este archivo incluye las dependencias de producción mediante una referencia a `requirements.txt` y añade las librerías necesarias para desarrollo, testing y evaluación RAGAS.

Para instalar todas las dependencias, se ejecuta desde la raíz del proyecto:

```bash
python -m pip install -r requirements-dev.txt
```


### 6.2. Selección de preguntas

Las preguntas se seleccionan mediante sus identificadores en `evaluation/config.py`, utilizando las listas `REDUCED_ANSWERABLE` y `REDUCED_UNANSWERABLE`.

El modo de evaluación se establece en la variable `mode` de `evaluate.py`.


### 6.3. Inicio de una nueva evaluación

Para iniciar una evaluación nueva, en `evaluate.py` se establece:

- `resume = False`
- `filename = None`

A continuación, se ejecuta desde la raíz del proyecto:

```bash
python -m evaluation.evaluate
```

El sistema genera un nuevo archivo JSON para almacenar los resultados.


### 6.4. Reanudación de una evaluación interrumpida

Para continuar una evaluación anterior, en `evaluate.py` se establece:

- `resume = True`
- `filename = "nombre_del_archivo.json"`

El nombre debe corresponder al archivo generado en la ejecución anterior.

A continuación, se vuelve a ejecutar:

```bash
python -m evaluation.evaluate
```

El sistema carga los resultados existentes y continúa con las preguntas pendientes.


### 6.5. Consulta de resultados

Para consultar las métricas de una evaluación, se ejecuta:

```bash
python -m evaluation.leer_metricas
```

Por defecto, se analiza `evaluation_all_questions.json`.

También se puede indicar otro archivo como argumento:

```bash
python -m evaluation.leer_metricas nombre_del_archivo.json
```
