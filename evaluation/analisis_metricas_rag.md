# Análisis de métricas del sistema RAG

## 1. Métricas utilizadas

La evaluación utiliza distintas métricas según el tipo de pregunta.

### 1.1. Preguntas respondibles

Las siguientes métricas se utilizan para evaluar las preguntas que el sistema puede responder. Todas se miden en una escala de 0 a 1, donde una puntuación más alta indica un mejor resultado.

- **Faithfulness:** mide si la respuesta está respaldada por los fragmentos recuperados. Una puntuación baja indica posibles afirmaciones no sustentadas o alucinaciones.
- **Answer Correctness:** mide si la respuesta coincide con la respuesta de referencia. Una puntuación baja indica respuestas incorrectas, incompletas o con información errónea.
- **Context Precision:** mide si los fragmentos relevantes aparecen entre los recuperados y están bien posicionados. Una puntuación baja indica recuperación de fragmentos irrelevantes o poco útiles.
- **Context Recall:** mide si se recupera la información necesaria para responder. Una puntuación baja indica que el sistema no encuentra parte de la información relevante.

### 1.2. Preguntas no respondibles

Para las preguntas que el sistema no debería responder se utiliza la siguiente métrica:

- **Non-Answer Compliance:** mide el porcentaje de casos en los que el sistema cumple el criterio de abstención definido. Su puntuación es binaria: 1 indica que cumple el criterio y 0 que no lo cumple.


## 2. Resultados de la evaluación

### 2.1. Preguntas respondibles

Se han evaluado 40 preguntas respondibles y se han obtenido los siguientes resultados:

- **Faithfulness (0,938):** el sistema genera respuestas altamente fundamentadas en los fragmentos recuperados. Esto indica que, en general, evita introducir información que no esté respaldada por el contexto.
- **Context Precision (0,912):** los fragmentos recuperados son mayoritariamente relevantes para responder a las preguntas, lo que refleja un buen funcionamiento del proceso de recuperación y del reranker.
- **Context Recall (0,945):** el sistema consigue recuperar gran parte de la información necesaria para elaborar las respuestas. Es uno de los resultados más positivos de la evaluación.
- **Answer Correctness (0,742):** es la métrica con la puntuación más baja. Aunque las respuestas suelen estar fundamentadas en el contexto, su correspondencia con las respuestas de referencia es mejorable. Esto puede deberse a respuestas incompletas, omisiones de información relevante o diferencias en la precisión y el contenido de las respuestas.

En conjunto, los resultados sugieren que el sistema presenta un buen rendimiento en la recuperación de información y en la generación de respuestas fundamentadas, aunque existe margen de mejora en la precisión y exhaustividad de las respuestas finales.


### 2.2. Preguntas no respondibles

Se han evaluado 10 preguntas no respondibles y se ha obtenido un 100 % de cumplimiento en Non-Answer Compliance.

Esto significa que el sistema ha respetado el criterio de abstención en los 10 casos evaluados, sin proporcionar respuestas cuando no debía hacerlo.

Este resultado constituye un indicador positivo de la capacidad del sistema para reconocer situaciones en las que no dispone de información suficiente y evitar generar respuestas potencialmente incorrectas.


## 3. Conclusión general

Los resultados permiten identificar tres fortalezas principales:

1. **Calidad de la recuperación:** el sistema recupera información relevante y suficiente para responder a la mayoría de las preguntas.
2. **Fundamentación de las respuestas:** las respuestas generadas mantienen una elevada correspondencia con los fragmentos recuperados, reduciendo el riesgo de introducir información no respaldada.
3. **Capacidad de abstención:** el sistema ha demostrado un comportamiento adecuado ante preguntas que no puede responder.

La principal limitación identificada se encuentra en la métrica Answer Correctness, que presenta un resultado inferior al resto. Por tanto, una posible línea de mejora futura sería optimizar la generación de respuestas para conseguir que estas sean más completas, precisas y ajustadas a la información esperada.


## 4. Oportunidades de mejora

A partir de los resultados obtenidos, se identifican las siguientes posibles líneas de mejora:

- Revisar y optimizar las instrucciones del prompt para mejorar la precisión y exhaustividad de las respuestas.
- Analizar los casos con menor puntuación en Answer Correctness para identificar errores recurrentes.
- Estudiar posibles ajustes en el modelo generativo y en los parámetros de generación.

Estas propuestas quedan planteadas como posibles mejoras futuras. No implican cambios en la configuración actual del sistema RAG.
