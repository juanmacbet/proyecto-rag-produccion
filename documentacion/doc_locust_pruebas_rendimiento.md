# Pruebas de rendimiento con Locust

## 1. Introducción

Este documento describe las pruebas de rendimiento realizadas sobre la API del sistema RAG utilizando Locust.

El objetivo es evaluar el comportamiento de la API ante múltiples solicitudes, medir los tiempos de respuesta y comprobar la estabilidad del servicio, así como analizar el rendimiento del procesamiento RAG.

Se han realizado dos pruebas diferenciadas:

- **Endpoint `/health`:** prueba de carga para evaluar la capacidad de respuesta de la API ante múltiples usuarios simultáneos.
- **Endpoint `/ask`:** prueba controlada para medir los tiempos de respuesta del procesamiento RAG, incluyendo la recuperación de documentos, el reranking y la generación de respuestas mediante Gemini.


## 2. Instalación y configuración

Locust se instala como dependencia de desarrollo, sin incorporarse a las dependencias de producción ni a la imagen Docker.

La dependencia está declarada en `requirements-dev.txt`:

```bash
python -m pip install -r requirements-dev.txt
```

### 2.1. Estructura de archivos

Las pruebas se encuentran organizadas en la carpeta `locust/`:

- `locustfile_health.py`: configuración de la prueba de carga del endpoint `/health`.
- `locustfile_ask.py`: configuración de la prueba controlada del endpoint `/ask`.

### 2.2. Inicio de Locust

Para ejecutar una prueba se utiliza el siguiente comando, indicando el archivo correspondiente:

```bash
locust -f locust/locustfile_nombre.py --host http://localhost:8000
```

La interfaz web de Locust estará disponible en:

`http://localhost:8089`


## 3. Ejecución de las pruebas y resultados

Se realizaron dos pruebas diferenciadas sobre la API:

- Una prueba de carga sobre `/health`, utilizando varios usuarios simultáneos.
- Una prueba controlada sobre `/ask`, utilizando un único usuario para medir el tiempo de respuesta del procesamiento RAG y respetar los límites de solicitudes establecidos en la API.

### 3.1. Prueba de carga del endpoint `/health`

**Configuración de la prueba:**

- Usuarios simulados: 10.
- Tasa de incorporación: 2 usuarios por segundo.
- Duración aproximada: 1 minuto.
- Método HTTP: GET.
- Endpoint: `/health`.

**Resultados obtenidos:**

![health](../images/locust_health.png)

**Análisis:**

El endpoint respondió correctamente a las 381 solicitudes, sin registrar errores.

El tiempo medio de respuesta fue de 7,19 ms y el percentil 95 se situó en 10 ms. Esto indica que el endpoint de salud mantuvo tiempos de respuesta bajos durante la prueba.


### 3.2. Prueba controlada del endpoint `/ask`

**Configuración de la prueba:**

- Usuarios simulados: 1.
- Tasa de incorporación: 1 usuario por segundo.
- Duración aproximada: 2 minutos.
- Método HTTP: POST.
- Endpoint: `/ask`.
- Tiempo de espera entre solicitudes: entre 30 y 35 segundos.

**Resultados obtenidos:**

![ask](../images/locust_ask.png)

**Análisis:**

Las cuatro solicitudes finalizaron correctamente, sin registrar errores.

El tiempo medio de respuesta fue de aproximadamente 1,17 segundos. El percentil 95 se situó en 1,7 segundos, lo que refleja el tiempo de respuesta del procesamiento completo de una consulta RAG, incluyendo la recuperación de documentos y la generación de la respuesta mediante Gemini.

La prueba se realizó con un único usuario y un intervalo amplio entre solicitudes para respetar los límites de peticiones de la API.


## 4. Conclusiones

Las pruebas realizadas permiten comprobar el comportamiento de la API desde dos perspectivas: la capacidad de respuesta de sus endpoints y el tiempo necesario para procesar consultas RAG completas.

La prueba de `/health` permite observar la respuesta del servicio ante solicitudes concurrentes, mientras que la prueba de `/ask` aporta una referencia del tiempo de procesamiento de una consulta real.

Estas pruebas complementan la monitorización mediante Prometheus y Grafana, ya que permiten relacionar los tiempos de respuesta y los posibles errores con el consumo de recursos de los contenedores.

Como limitación, las pruebas realizadas no constituyen un análisis exhaustivo de capacidad ni permiten establecer el número máximo de usuarios concurrentes que soportaría el sistema. Para ello sería necesario realizar pruebas de carga específicas sobre `/ask`, teniendo en cuenta sus límites de peticiones y el consumo de la API de Gemini.
