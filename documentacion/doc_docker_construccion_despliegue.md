# Construcción y despliegue del entorno Docker

## 1. Introducción

Este documento describe el proceso de construcción, configuración y despliegue del entorno Docker del proyecto RAG en producción.

El entorno Docker permite ejecutar la API RAG y los servicios de monitorización de forma aislada, reproducible y persistente, facilitando su puesta en marcha, mantenimiento y recuperación ante posibles incidencias.

Se documentan la configuración de los contenedores, la construcción de las imágenes, el despliegue de los servicios, las comprobaciones de funcionamiento y las operaciones básicas de gestión del entorno.


## 2. Arquitectura del entorno

El entorno Docker está compuesto por cuatro servicios que trabajan conjuntamente:

- **rag-api:** ejecuta la API FastAPI y el sistema RAG, encargado de recibir las preguntas, recuperar información y generar respuestas.
- **Prometheus:** recopila métricas de la API y de los contenedores para su monitorización.
- **Grafana:** permite visualizar las métricas recopiladas mediante dashboards.
- **cAdvisor:** recoge métricas sobre el uso de recursos de los contenedores, como CPU y memoria.

Los servicios se ejecutan en contenedores independientes y se comunican mediante la red definida en Docker Compose. La API expone el puerto 8000, Prometheus el 9090, Grafana el 3000 y cAdvisor el 8080.


## 3. Configuración de Docker

La configuración del entorno Docker se define mediante los siguientes archivos:

- **`Dockerfile`:** define la construcción de la imagen de la API RAG, incluyendo la imagen base, la instalación de dependencias y la configuración necesaria para ejecutar la aplicación.
- **`docker-compose.yml`:** define los servicios que componen el entorno, sus imágenes, puertos, volúmenes, redes y políticas de reinicio.
- **`.dockerignore`:** especifica los archivos y directorios que se excluyen del contexto de construcción de la imagen, evitando incluir elementos innecesarios.

Estos archivos permiten definir de forma reproducible la configuración del entorno y el comportamiento de los servicios.


## 4. Construcción de las imágenes

### 4.1. Dockerfile de la API

El archivo `Dockerfile` define la construcción de la imagen que ejecutará la API RAG.

El proceso de construcción se compone de los siguientes pasos:

1. **Imagen base:** se utiliza `python:3.11-slim`, una imagen ligera que incorpora Python 3.11.
2. **Directorio de trabajo:** se establece `/app` como directorio de trabajo dentro del contenedor.
3. **Dependencias del sistema:** se instala `libgomp1`, necesaria para determinadas operaciones de las librerías utilizadas.
4. **Dependencias Python:** se copia `requirements.txt` y se instalan las librerías necesarias para ejecutar la aplicación.
5. **Código de la aplicación:** se copia el directorio `app/` al contenedor.
6. **Directorio de datos:** se crea `/app/data`, donde estarán disponibles los recursos del sistema RAG mediante el volumen configurado en Docker Compose.
7. **Puerto:** se declara el puerto 8000, utilizado por FastAPI.
8. **Arranque:** se configura Uvicorn para iniciar la aplicación mediante `app.main:app`, escuchando en todas las interfaces del contenedor.

La imagen resultante contiene el entorno Python, las dependencias y el código necesario para ejecutar la API.


### 4.2. Configuración de Docker Compose

El archivo `docker-compose.yml` define los cuatro servicios del entorno:

- **rag-api:** construye su imagen a partir del `Dockerfile` del proyecto, utiliza las variables de entorno del archivo `.env` y publica el puerto 8000.
- **Prometheus:** utiliza la imagen oficial de Prometheus, carga su configuración desde `prometheus.yml` y publica el puerto 9090.
- **Grafana:** utiliza la imagen oficial de Grafana y publica el puerto 3000.
- **cAdvisor:** utiliza su imagen correspondiente y recopila información sobre los recursos de los contenedores, publicando el puerto 8080.

La configuración incorpora los siguientes volúmenes:

- `./data:/app/data`: proporciona a la API los archivos de conocimiento almacenados en el equipo anfitrión.
- `model_cache`: conserva los modelos descargados de Hugging Face.
- `prometheus_data`: conserva los datos recopilados por Prometheus.
- `grafana_data`: conserva la configuración y los datos de Grafana.

Los servicios tienen configurada la política de reinicio `unless-stopped`, que permite reiniciarlos automáticamente ante determinadas interrupciones, salvo que se hayan detenido manualmente.


### 4.3. Construcción de las imágenes

Para construir la imagen de la API se ejecuta desde la raíz del proyecto:

```bash
docker compose build rag-api
```

Docker utiliza el `Dockerfile` para generar la imagen con el entorno Python, las dependencias y el código necesarios para ejecutar la API.

Este comando construye la imagen, pero no inicia el contenedor.


## 5. Despliegue del entorno

Antes de iniciar el entorno, es necesario comprobar que se cumplen los siguientes requisitos:

- Docker Desktop está instalado y en ejecución.
- El archivo `.env` está configurado con la variable `GEMINI_API_KEY`.
- El directorio `data/` contiene los archivos `chunks.pkl` y `faiss.index`, necesarios para el funcionamiento del sistema RAG.

### 5.1. Inicio del entorno

Para desplegar todos los servicios definidos en `docker-compose.yml`, se ejecuta desde la raíz del proyecto:

```bash
docker compose up -d
```

Docker Compose crea e inicia los contenedores, configura la red interna y crea los volúmenes necesarios.

La opción `-d` permite ejecutar los servicios en segundo plano.

Una vez iniciado el entorno, es necesario comprobar que todos los contenedores están funcionando correctamente.


### 5.2. Comprobación del estado de los contenedores

Una vez iniciado el entorno, se puede comprobar el estado de los servicios mediante:

```bash
docker compose ps
```

Este comando muestra los contenedores definidos en Docker Compose, su estado y los puertos publicados.

En un despliegue correcto, los cuatro servicios deben aparecer en estado `Up`.

### 5.3. Comprobación de la API

Para verificar que la API está operativa se realizan las siguientes comprobaciones:

- **Endpoint `/health`:** se accede a `http://localhost:8000/health` y se comprueba que devuelve HTTP 200 y el estado `ok`.
- **Documentación interactiva:** se accede a `http://localhost:8000/docs` para consultar y probar los endpoints.
- **Endpoint `/ask`:** se envía una pregunta mediante una petición POST y se comprueba que devuelve HTTP 200 junto con la pregunta y la respuesta generada.

La prueba de `/ask` permite verificar el funcionamiento integrado de la API, la recuperación mediante FAISS, el reranking y la generación de respuestas mediante Gemini.


### 5.4. Verificación de cAdvisor

cAdvisor permite monitorizar el consumo de recursos de los contenedores Docker.

Para acceder a su interfaz web se utiliza la siguiente dirección:

`http://localhost:8080`

Desde esta interfaz se pueden consultar estadísticas relacionadas con:

- **CPU:** consumo de procesador de cada contenedor.
- **Memoria:** cantidad de memoria utilizada por los contenedores.
- **Red:** tráfico de red entrante y saliente.
- **Sistema de archivos:** estadísticas de lectura y escritura.

En este proyecto, cAdvisor permite observar el comportamiento de los contenedores que ejecutan la API RAG y los servicios de monitorización.

Sus métricas son recopiladas por Prometheus y posteriormente representadas en Grafana, lo que facilita el análisis del consumo de recursos durante las pruebas de carga y el funcionamiento habitual del sistema.

La comprobación de `http://localhost:8080` confirma que la interfaz de cAdvisor está accesible.


### 5.5. Comprobación de Prometheus

Para comprobar que Prometheus está recopilando métricas correctamente, se accede a su interfaz web:

`http://localhost:9090/targets`

Esta pantalla muestra los objetivos configurados en Prometheus y el estado de cada uno.

En nuestro entorno aparecen dos objetivos:

- **rag-api:** recopila las métricas expuestas por la API FastAPI mediante el endpoint `/metrics`.
- **cadvisor:** recopila métricas relacionadas con el uso de recursos de los contenedores Docker.

Ambos objetivos aparecen en estado `UP`, lo que confirma que Prometheus puede conectarse a sus endpoints y recopilar las métricas correctamente.


### 5.6. Configuración de Grafana

Para comprobar que Grafana funciona correctamente, se accede a:

`http://localhost:3000`

Grafana utiliza Prometheus como origen de datos para visualizar las métricas recopiladas durante la ejecución del entorno.

Para configurar la conexión, se añade Prometheus como origen de datos utilizando la siguiente dirección:

`http://prometheus:9090`

Esta dirección permite la comunicación entre ambos servicios a través de la red interna de Docker Compose.

A continuación, se crea el dashboard `Monitorizacion RAG`, que incluye los siguientes paneles:

- **Disponibilidad API:** muestra el estado de conexión de la API mediante la métrica `up`.
- **Solicitudes HTTP por segundo:** representa la tasa de peticiones recibidas por la API.
- **Latencia HTTP (p95):** muestra el tiempo de respuesta correspondiente al percentil 95.
- **Uso de memoria de contenedores:** representa la memoria utilizada por los contenedores Docker.
- **Uso de CPU de contenedores:** muestra el consumo de CPU de los contenedores.

El dashboard permite consultar conjuntamente el estado del servicio, la actividad de la API y el consumo de recursos del entorno.



