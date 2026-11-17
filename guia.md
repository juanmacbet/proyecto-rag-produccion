# Guía de diagnóstico y resolución de incidencias

## 1. Puntos de diagnóstico del sistema

### Docker y Docker Compose
Permiten comprobar el estado de los contenedores y el funcionamiento de los servicios.

Se utilizan para detectar:
- Contenedores detenidos o que se reinician continuamente.
- Fallos durante el arranque.
- Problemas de ejecución de los servicios.
- Consumo elevado de CPU y memoria.

**Comandos principales:**
- `docker compose ps -a`: consultar el estado de los contenedores.
- `docker stats`: consultar el consumo de CPU y memoria.

![Stats Docker](images/guia_stats_docker.png)


### Grafana
Permite visualizar el estado general del sistema mediante el dashboard de monitorización.

Se utiliza para detectar:
- Caídas o pérdida de disponibilidad de la API.
- Aumento de errores en las solicitudes HTTP.
- Incrementos en los tiempos de respuesta.
- Consumo elevado de CPU o memoria.

![Grafana](images/guia_grafana.png)


### Prometheus
Permite consultar y analizar las métricas recopiladas automáticamente de los servicios.

Se utiliza para:
- Comprobar la disponibilidad de los servicios monitorizados.
- Consultar el número de solicitudes y errores HTTP.
- Analizar los tiempos de respuesta.
- Investigar la evolución del consumo de recursos.

**Consultas principales (PromQL):**
- `up`: comprobar si Prometheus consigue acceder al endpoint de métricas de los servicios monitorizados.
- `http_requests_total`: consultar el número de solicitudes HTTP, clasificadas por endpoint y código de estado.
- `rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m])`: calcular la latencia media de las solicitudes HTTP durante los últimos cinco minutos.


### Logs de Docker
Permiten examinar los mensajes generados por la aplicación durante su ejecución.

**Comando principal:**
- `docker compose logs rag-api`: consultar los registros del contenedor de la API.

Se utilizan para identificar:
- Excepciones y errores internos.
- Problemas de autenticación o conexión con Gemini.
- Errores al cargar archivos o índices FAISS.
- Fallos durante la inicialización o generación de respuestas.


### Endpoints de la API
Permiten comprobar directamente si la API responde a las solicitudes.

Se utilizan para:
- `/health`: comprobar el estado de la API.
- `/ask`: comprobar el funcionamiento de las consultas RAG.
- `/metrics`: comprobar que el endpoint de métricas está disponible.


### Archivos de configuración
Permiten revisar los parámetros que determinan el funcionamiento de la aplicación y sus servicios.

Se utilizan para localizar:
- Variables de entorno incorrectas.
- Credenciales inválidas.
- Rutas incorrectas o archivos necesarios ausentes.
- Errores en la configuración de Docker Compose.



## 2. Incidencias de prueba

### Incidencia 1. Caída de la API

**Problema:** La API deja de estar disponible y no permite atender solicitudes.

**Causa:** Detención intencionada del contenedor `rag-api`.

**Detección y diagnóstico:**

1. **Estado del contenedor:** consultar el estado de los contenedores mediante `docker compose ps -a` e identificar que `rag-api` aparece como `Exited`.

**Solución:** Iniciar de nuevo el contenedor mediante `docker compose start`.

**Verificación:**
- Docker muestra el estado del contenedor `rag-api` como `Up`.
- Grafana refleja que la API vuelve a estar disponible.
- Prometheus confirma que el servicio vuelve a estar accesible para la recopilación de métricas (`up{job="rag-api"} = 1`).


### Incidencia 2. Error en la generación de respuestas

**Problema:** La API devuelve HTTP 500 al realizar consultas mediante el endpoint `/ask`.

**Causa:** Configuración de una API key inválida para Gemini.

**Detección y diagnóstico:**

1. **Reproducción:** realizar una consulta a `/ask` y confirmar que devuelve HTTP 500. Esto confirma que la API está atendiendo solicitudes, por lo que no es necesario comprobar su disponibilidad general.
2. **Métricas de errores:** consultar en Prometheus `http_requests_total` para identificar qué endpoints están afectados por errores HTTP 5xx y comprobar la frecuencia de dichos errores.
3. **Análisis de logs:** consultar los logs del contenedor mediante Docker Compose para localizar la excepción.
4. **Identificación de la causa:** interpretar el error `API_KEY_INVALID` y confirmar que Gemini está rechazando la clave.

**Solución:** Restaurar la API key válida en `.env` y recrear el contenedor mediante Docker Compose.

**Verificación:**
- Una nueva consulta a `/ask` devuelve HTTP 200.
- La respuesta se genera correctamente.


### Incidencia 3. Error al cargar el índice FAISS

**Problema:** La API no consigue arrancar y deja de estar disponible.

**Causa:** El archivo `faiss.index` no se encuentra en la ruta esperada porque se había cambiado su nombre.

**Detección y diagnóstico:**

1. **Estado del contenedor:** consultar el estado de los contenedores mediante Docker Compose y comprobar que `rag-api` no consigue mantenerse en ejecución o aparece como `Exited`.
2. **Análisis de logs:** consultar los logs del contenedor mediante Docker Compose para localizar el error producido durante la inicialización.
3. **Identificación de la causa:** detectar la excepción `FileNotFoundError` e identificar que falta `/app/data/faiss.index`.

**Solución:** Restaurar el nombre original del archivo (`faiss.index`) y reiniciar el contenedor mediante Docker Compose.

**Verificación:**
- Docker muestra el contenedor como `Up`.
- Prometheus devuelve `1` en `up{job="rag-api"}`.
- Una consulta al endpoint `/ask` devuelve HTTP 200 y una respuesta generada correctamente.