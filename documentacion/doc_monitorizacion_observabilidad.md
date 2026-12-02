# Sistema de Monitorización y Observabilidad

## 1. Introducción

El proyecto incorpora un sistema de monitorización y observabilidad para supervisar el comportamiento de la aplicación y los recursos de la infraestructura durante su ejecución.

Para ello, integra Prometheus como sistema de recopilación de métricas, Grafana para su visualización y cAdvisor para obtener información sobre el uso de recursos de los contenedores.

Esta integración permite disponer de una visión del estado del entorno, analizar su comportamiento y facilitar la identificación de posibles anomalías.

## 2. Arquitectura de monitorización

La arquitectura de monitorización se compone de tres servicios integrados mediante Docker Compose: Prometheus, Grafana y cAdvisor.

- **Prometheus:** recopila periódicamente las métricas de la API RAG y de cAdvisor, utilizando un intervalo de consulta de 15 segundos.
- **cAdvisor:** recoge información sobre el uso de recursos y el comportamiento de los contenedores Docker.
- **Grafana:** utiliza Prometheus como fuente de datos para consultar y visualizar las métricas mediante dashboards.

La comunicación entre los servicios se realiza a través de la red interna de Docker, permitiendo centralizar la recopilación y visualización de métricas del entorno.

## 3. Recopilación de métricas con Prometheus

`http://localhost:9090`

Prometheus se encarga de recopilar periódicamente las métricas expuestas por los servicios monitorizados mediante un mecanismo de consulta (*scraping*).

La configuración define dos objetivos de recopilación:

- **rag-api:** consulta el endpoint `/metrics` de la API para obtener métricas relacionadas con su funcionamiento.
- **cadvisor:** consulta el puerto 8080 de cAdvisor para recopilar métricas sobre los recursos de los contenedores.

El intervalo de recopilación está establecido en 15 segundos, permitiendo actualizar periódicamente la información almacenada en Prometheus.

## 4. Visualización de métricas con Grafana

`http://localhost:3000`

Grafana se utiliza para consultar y visualizar las métricas recopiladas por Prometheus mediante dashboards.

La integración se realiza configurando Prometheus como fuente de datos (*data source*), lo que permite construir paneles para supervisar el comportamiento de la API y los recursos utilizados por los contenedores.

Los dashboards facilitan la interpretación de las métricas y permiten obtener una visión general del estado y funcionamiento de la infraestructura.

## 5. Monitorización de contenedores con cAdvisor

`http://localhost:8080`

cAdvisor permite recopilar métricas relacionadas con el uso de recursos de los contenedores Docker, proporcionando información sobre su comportamiento durante la ejecución.

El servicio expone estas métricas en el puerto 8080, desde donde Prometheus las consulta periódicamente y las almacena para su posterior análisis y visualización en Grafana.

Esta integración permite observar el consumo de recursos de la infraestructura contenerizada y complementar las métricas específicas de la API.

## 6. Validación del sistema

La validación del sistema de monitorización se realizó comprobando el funcionamiento de los servicios y la correcta comunicación entre sus componentes.

Se verificaron los siguientes aspectos:

- **Prometheus:** disponibilidad de la interfaz web y estado operativo de los objetivos de recopilación (*targets*).
- **Grafana:** acceso a la interfaz web y conexión correcta con Prometheus como fuente de datos.
- **cAdvisor:** disponibilidad del servicio y recopilación de métricas de los contenedores.

Estas comprobaciones permiten verificar que la infraestructura de monitorización está correctamente integrada y que los datos recopilados pueden consultarse desde Grafana.

## 7. Capturas del entorno de monitorización

### Dashboard de Grafana

![Dashboard de monitorización de Grafana](../images/grafana_monitorizacion.png)

### Recopilación de métricas en Prometheus

![Objetivos de recopilación de Prometheus](../images/prometheus_recopila_metricas.png)