# Estructura de tests, ejecución e intregración continua con GitHub Actions 

# 1. Estructura de tests

## 1.1. Tests de modelos (`test_models.py`)

Este archivo contiene cuatro tests para comprobar la validación del modelo `QuestionRequest`, definido en `app/models.py`.

Se comprueban los siguientes casos:

- `test_valid_question`: verifica que se acepta una pregunta válida.
- `test_empty_question`: comprueba que se rechazan las preguntas vacías.
- `test_question_exceeds_max_length`: verifica que se rechazan las preguntas que superan los 400 caracteres.
- `test_question_at_max_length`: comprueba que se acepta una pregunta con exactamente 400 caracteres.

Para comprobar los casos inválidos se utiliza `pytest.raises(ValidationError)`, verificando que Pydantic genera el error de validación esperado.


## 1.2. Tests de la lógica RAG (`test_rag.py`)

Este archivo contiene seis tests para comprobar la construcción del prompt y el funcionamiento de la función `ask_question()`.

Se comprueban los siguientes casos:

- `test_build_prompt`: verifica que el prompt se construye correctamente a partir de la pregunta y el contexto recuperado.
- `test_ask_question_rejects_empty_question`: comprueba que se rechazan las preguntas vacías.
- `test_ask_question_rejects_non_string_question`: verifica que se rechazan entradas que no son cadenas de texto.
- `test_ask_question_success`: comprueba el funcionamiento correcto del flujo RAG y la generación de una respuesta.
- `test_ask_question_without_valid_chunks`: verifica el comportamiento cuando no se recuperan fragmentos válidos.
- `test_ask_question_without_gemini_response`: comprueba el comportamiento cuando Gemini no devuelve una respuesta válida.

Para ejecutar estas pruebas sin depender de servicios externos ni cargar recursos reales, se utilizan mocks que simulan las dependencias de FAISS, los modelos de embeddings, el reranking y Gemini.


## 1.3. Tests de la API (`test_api.py`)

Este archivo contiene cinco tests para comprobar el comportamiento de los endpoints de la API.

Se utiliza `TestClient` de FastAPI para realizar peticiones HTTP sin necesidad de iniciar el servidor.

Se comprueban los siguientes casos:

- `test_health`: verifica que el endpoint `/health` devuelve una respuesta correcta (HTTP 200).
- `test_ask_success`: comprueba que `/ask` procesa correctamente una pregunta y devuelve una respuesta.
- `test_ask_value_error`: verifica que los errores de tipo `ValueError` se traducen en una respuesta HTTP 400.
- `test_ask_unexpected_error`: comprueba que los errores inesperados se traducen en una respuesta HTTP 500.
- `test_ask_empty_question`: verifica que una pregunta vacía es rechazada con una respuesta HTTP 422.

La función `ask_question()` se sustituye por una implementación simulada para probar los endpoints sin ejecutar el sistema RAG real.


## 2. Ejecución de los tests

Para ejecutar todos los tests del proyecto desde la raíz del repositorio, se utiliza el siguiente comando:

```bash
python -m pytest -q
```

La opción `-q` muestra un resumen de los resultados sin información adicional innecesaria.

El resultado esperado es:

```text
15 passed
```

Las dependencias necesarias para ejecutar las pruebas están recogidas en `requirements-dev.txt`, que incluye las dependencias principales del proyecto y las herramientas de testing, como `pytest` y `httpx`.


## 3. Integración continua con GitHub Actions

La integración continua está configurada en `.github/workflows/tests.yml`.

El workflow se ejecuta automáticamente cuando se realiza un `push` o se abre una `pull request` dirigida a la rama `main`.

El proceso realiza los siguientes pasos:

1. Descarga el repositorio.
2. Configura el entorno con Python 3.11.
3. Instala las dependencias definidas en `requirements-dev.txt`.
4. Ejecuta todos los tests mediante `python -m pytest -q`.

Si todos los tests pasan, la ejecución aparece como `Success` en GitHub Actions. Si alguno falla, la ejecución aparece como fallida.

La configuración permite comprobar automáticamente que los cambios no rompen las pruebas existentes antes de integrarlos en la rama principal.


## 4. Resultado de las pruebas

La implementación cuenta con un total de **15 tests automatizados**:

- 4 tests de modelos.
- 6 tests de la lógica RAG.
- 5 tests de los endpoints de la API.

La ejecución local finalizó correctamente con los 15 tests superados.

También se verificó el funcionamiento de GitHub Actions, cuya ejecución terminó con estado `Success`.

De esta forma, el proyecto dispone de pruebas automatizadas y de un proceso de integración continua (CI) que ejecuta dichas pruebas al subir cambios o abrir pull requests hacia `main`.

![Success](../images/github_actions_success.png)