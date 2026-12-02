# Sistema RAG y API FastAPI

## 1. Introducción

El sistema implementa una arquitectura de generación aumentada por recuperación (RAG) que permite responder preguntas a partir de información almacenada en una base de conocimiento.

Para ello, combina un mecanismo de recuperación de información mediante búsqueda vectorial con un modelo de lenguaje encargado de generar respuestas utilizando los fragmentos recuperados.

La interacción con el sistema se realiza mediante una API desarrollada con FastAPI, que recibe las preguntas y devuelve las respuestas generadas.


## 2. Arquitectura y organización

La aplicación está organizada en los siguientes módulos, cada uno con una responsabilidad específica:

- **`main.py`**: define la aplicación FastAPI y sus endpoints.
- **`rag.py`**: contiene la lógica principal del sistema RAG, incluyendo la recuperación de información y la generación de respuestas.
- **`models.py`**: define los modelos de datos utilizados para validar las peticiones y estructurar las respuestas.
- **`config.py`**: centraliza la configuración y las variables de entorno necesarias para el funcionamiento del sistema.
- **`logging_config.py`**: configura el sistema de registro de eventos y errores.
- **`__init__.py`**: identifica el directorio `app` como un paquete de Python.


## 3. Configuración del sistema

### 3.1. Modelos y parámetros de recuperación

La configuración de los modelos y parámetros del sistema RAG se centraliza en `config.py`.

Los modelos utilizados son:

- **Embeddings:** `all-MiniLM-L6-v2`, utilizado para transformar los fragmentos de texto y las consultas en vectores.
- **Reranker:** `cross-encoder/ms-marco-MiniLM-L-6-v2`, utilizado para volver a ordenar los fragmentos recuperados según su relevancia.
- **Modelo generativo:** `gemini-3.5-flash-lite`, encargado de generar las respuestas.

Los parámetros de recuperación son:

- `RETRIEVAL_K = 5`: número de fragmentos recuperados inicialmente.
- `FINAL_K = 2`: número de fragmentos seleccionados después del reranking.

También se definen las rutas de los archivos necesarios para cargar los fragmentos (`chunks.pkl`) y el índice vectorial FAISS (`faiss.index`), almacenados en el directorio `data/`.

### 3.2. Credenciales y variables de entorno

La aplicación utiliza una clave de API de Google Gemini para acceder al modelo generativo.

Esta credencial se almacena en la variable de entorno `GEMINI_API_KEY`, cargada desde el archivo `.env` mediante `python-dotenv`.

Al iniciar la aplicación, `config.py` comprueba que la variable esté definida. Si no se encuentra, se genera un error y se interrumpe la inicialización.

### 3.3. Frameworks y librerías

Las principales librerías utilizadas en la aplicación son:

- **Sentence Transformers:** generación de embeddings y reranking mediante los modelos configurados.
- **FAISS:** almacenamiento y búsqueda vectorial de los fragmentos de conocimiento.
- **Google GenAI:** integración con Gemini para la generación de respuestas.
- **FastAPI:** desarrollo de la API y gestión de las peticiones HTTP.
- **Uvicorn:** servidor ASGI utilizado para ejecutar la API.
- **SlowAPI:** control y limitación de peticiones a los endpoints.
- **Python-dotenv:** carga de las variables de entorno desde el archivo `.env`.

### 3.4. Endpoints de la API

La API dispone de dos endpoints principales:

- **GET `/health`**: comprueba que la API está operativa y devuelve el estado del servicio.
- **POST `/ask`**: recibe una pregunta mediante el campo `question` en formato JSON y devuelve la pregunta junto con la respuesta generada por el sistema RAG.

Ejemplo de petición a `/ask`:

```json
{
    "question": "Pregunta del usuario"
}
```

La respuesta incluye los campos `question` y `answer`.

Si se produce un error de validación, se devuelve HTTP 400. Los errores internos se gestionan mediante HTTP 500.

El endpoint `/ask` tiene un límite de 3 solicitudes por minuto. Además, la API incorpora un límite global de 12 solicitudes por minuto. Cuando se supera alguno de estos límites, se devuelve HTTP 429.


## 4. Funcionamiento del sistema

### 4.1. Inicialización de la aplicación

Al iniciar la aplicación, `main.py` crea la instancia de FastAPI y configura los componentes necesarios para gestionar las peticiones HTTP.

Durante la inicialización se configura el middleware de registro de solicitudes, el control de límites de peticiones y la instrumentación de métricas de Prometheus.

Cuando se importa el módulo `rag.py`, se comprueba la existencia de los archivos `chunks.pkl` y `faiss.index`, y se cargan los fragmentos de texto y el índice vectorial FAISS. También se verifica que ambos recursos contienen información válida.

A continuación, se inicializan los modelos de embeddings y reranking mediante Sentence Transformers y el cliente de Gemini para la generación de respuestas.

Estos recursos se cargan una sola vez y se reutilizan durante las distintas peticiones.

### 4.2. Recepción y validación de peticiones

La API recibe las solicitudes HTTP a través de sus endpoints.

El endpoint `GET /health` permite comprobar que el servicio está operativo.

El endpoint `POST /ask` recibe las preguntas del usuario en formato JSON. El cuerpo de la petición se valida mediante el modelo `QuestionRequest`, definido en `models.py`.

Este modelo exige que la petición incluya el campo `question`, con una cadena de texto de entre 1 y 400 caracteres. Si no se cumplen estas condiciones, FastAPI devuelve un error HTTP 422.

Una vez validada la petición, el endpoint pasa la pregunta a la función `ask_question()` de `rag.py`.

### 4.3. Control de solicitudes

Antes de procesar una pregunta, la API comprueba que no se hayan superado los límites de solicitudes establecidos.

Se aplican dos restricciones:

- **Límite individual:** un máximo de 3 solicitudes por minuto en el endpoint `/ask`, mediante SlowAPI.
- **Límite global:** un máximo de 12 solicitudes por minuto para el conjunto de la API, mediante un mecanismo propio basado en una cola de registros y un bloqueo.

Si se supera alguno de estos límites, la API rechaza la petición y devuelve HTTP 429.

### 4.4. Procesamiento de la pregunta mediante RAG

La función `ask_question()` comprueba que la pregunta sea una cadena de texto no vacía y elimina los espacios en blanco al principio y al final.

A continuación, comienza el proceso de recuperación de información:

1. **Generación del embedding:** Sentence Transformers transforma la pregunta en un vector numérico utilizando el modelo `all-MiniLM-L6-v2`.
2. **Recuperación mediante FAISS:** se realiza una búsqueda vectorial en el índice para obtener hasta 5 fragmentos candidatos.
3. **Validación de los fragmentos:** se descartan los resultados que no contienen texto válido.
4. **Reranking:** CrossEncoder evalúa la relevancia de los fragmentos recuperados respecto a la pregunta y los ordena de mayor a menor puntuación.
5. **Selección final:** se seleccionan los 2 fragmentos mejor valorados para construir el contexto.

### 4.5. Generación y devolución de la respuesta

Los fragmentos seleccionados se unen para formar el contexto que acompañará a la pregunta.

A partir de ambos elementos, `build_prompt()` construye el prompt que se envía al modelo generativo Gemini.

Las instrucciones establecen que la respuesta debe utilizar exclusivamente la información del contexto. Si este no contiene información suficiente, el modelo debe responder exactamente:

`Sorry, I can't help you with that.`

La respuesta se genera mediante el modelo `gemini-3.5-flash-lite`. Una vez recibida, se comprueba que contiene texto válido.

Finalmente, `ask_question()` devuelve la respuesta al endpoint `/ask`, que construye la respuesta HTTP en formato JSON con los campos `question` y `answer`.

### 4.6. Gestión de errores y registro de eventos

La aplicación incorpora mecanismos para detectar y gestionar errores durante el procesamiento de las solicitudes.

En el endpoint `/ask`:

- Los errores de validación generados durante el procesamiento de la pregunta se traducen en respuestas HTTP 400.
- Los errores internos no previstos se registran y se devuelven como HTTP 500, sin exponer detalles internos al usuario.
- Los errores de validación del cuerpo de la petición se gestionan mediante FastAPI, que devuelve HTTP 422.
- Los excesos de solicitudes se gestionan mediante HTTP 429.

El módulo `logging_config.py` centraliza el registro de eventos en formato JSON. La función `log_event()` permite registrar información estructurada sobre los acontecimientos de la aplicación.

Además, el middleware de `main.py` registra las solicitudes completadas, incluyendo el método HTTP, la ruta, el código de respuesta y la duración de la petición.


## 5. Ejecución del sistema

### 5.1. Requisitos previos

Para ejecutar la API mediante Docker Compose es necesario disponer de:

- **Docker Desktop:** con Docker Engine y Docker Compose disponibles.
- **Archivo `.env`:** contiene la clave de API `GEMINI_API_KEY` necesaria para acceder a Gemini.
- **Directorio `data/`:** contiene los archivos `chunks.pkl` y `faiss.index`. Este directorio se monta en el contenedor mediante un volumen de Docker (`./data:/app/data`), permitiendo que la API acceda a los recursos necesarios para realizar las búsquedas vectoriales.

### 5.2. Inicio de la API mediante Docker Compose

Desde la raíz del proyecto, ejecutar el siguiente comando para iniciar el servicio de la API en segundo plano:

```bash
docker compose up -d rag-api
```

Docker Compose crea e inicia el contenedor utilizando la configuración definida en `docker-compose.yml`.

La opción `-d` permite que el contenedor se ejecute en segundo plano, sin mantener la terminal ocupada.

### 5.3. Comprobación del funcionamiento

Una vez iniciado el contenedor, se puede comprobar que la API está operativa accediendo a los siguientes recursos:

- **Documentación interactiva:** `http://localhost:8000/docs`. Permite consultar los endpoints y realizar peticiones desde Swagger UI.
- **Health check:** `http://localhost:8000/health`. Devuelve el estado del servicio si la API está funcionando correctamente.

Para comprobar la generación de respuestas, se puede realizar una petición POST al endpoint `/ask`, enviando una pregunta en formato JSON:

```json
{
    "question": "Pregunta del usuario"
}
```

Si el procesamiento se completa correctamente, la API devuelve la pregunta y la respuesta generada por el sistema RAG.
