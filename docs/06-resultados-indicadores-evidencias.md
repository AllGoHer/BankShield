\# BANKSHIELD — Entregable 06

\# Resultados, indicadores de negocio y evidencias



\## 1. Propósito



Este documento consolida los resultados obtenidos durante las ejecuciones de BankShield y presenta los indicadores técnicos y de negocio que permiten evaluar el comportamiento de la plataforma.



El objetivo es demostrar cómo una arquitectura local de procesamiento de eventos puede integrar captura de transacciones, generación de señales de riesgo, evaluación mediante reglas, persistencia, transformación analítica y observabilidad.



Los resultados corresponden a datos sintéticos generados por el proyecto. No representan operaciones de una entidad financiera real.



\## 2. Contexto de los resultados



Los indicadores documentados proceden de ejecuciones verificadas de los componentes de BankShield.



Se distinguen tres perspectivas:



\- \*\*Procesamiento de datos:\*\* volumen y calidad de los registros transformados.

\- \*\*Analítica de negocio:\*\* distribución de transacciones, importes y decisiones de riesgo.

\- \*\*Evaluación retrospectiva:\*\* comparación de decisiones registradas frente a las etiquetas sintéticas de fraude.



Los resultados de Silver y Gold corresponden a snapshots de ejecución. No deben interpretarse como cifras actuales en tiempo real ni como un histórico completo e inmutable de todas las ejecuciones.



\## 3. Resultados de la capa Silver



La transformación Bronze-to-Silver se ejecutó mediante Polars.



| Indicador | Resultado |

|---|---:|

| Filas procesadas | 8,550 |

| Filas válidas | 8,550 |

| Filas inválidas | 0 |

| Columnas del resultado | 25 |

| Tamaño del archivo Parquet | 486,122 bytes |



\### 3.1 Distribución por canal



| Canal | Registros |

|---|---:|

| CARD | 4,333 |

| DIGITAL | 1,675 |

| TRANSFER | 2,542 |

| \*\*Total\*\* | \*\*8,550\*\* |



\### 3.2 Interpretación



La ejecución documentada produjo 8,550 registros válidos, sin registros inválidos en ese snapshot.



El resultado demuestra la ejecución de una transformación por lotes desde Bronze hacia un formato columnar Parquet, utilizando Polars.



Este resultado no demuestra por sí solo calidad histórica permanente, ausencia de duplicados en todas las ejecuciones ni cumplimiento de un SLA.



\## 4. Resultados de la capa Gold



Los modelos Gold se construyen mediante consultas SQL sobre las tablas operacionales de PostgreSQL.



La ejecución documentada tiene el siguiente timestamp de generación:



`2026-12-27 05:51:37.165635+00`



\### 4.1 Indicadores generales de transacciones



| Indicador | Resultado |

|---|---:|

| Transacciones contabilizadas | 10,426 |

| Importe total observado | S/ 11,521,672.11 |

| Canales analizados | 3 |



\### 4.2 Distribución por canal



| Canal | Transacciones | Importe observado |

|---|---:|---:|

| CARD | 5,306 | S/ 6,089,241.66 |

| DIGITAL | 2,028 | S/ 2,188,920.62 |

| TRANSFER | 3,092 | S/ 3,243,509.83 |

| \*\*Total\*\* | \*\*10,426\*\* | \*\*S/ 11,521,672.11\*\* |



Estos importes representan valores agregados de transacciones sintéticas expresados en PEN.



\### 4.3 Interpretación de negocio



La agregación por canal permite identificar diferencias en el volumen y valor económico de las operaciones.



Esta segmentación proporciona una base para:



\- Comparar la actividad entre canales.

\- Identificar concentraciones de volumen transaccional.

\- Analizar la exposición económica observada.

\- Relacionar los indicadores transaccionales con las decisiones del motor de riesgo.



Los resultados no deben interpretarse como pérdidas económicas reales ni como fraude confirmado en todos los registros etiquetados.



\## 5. Resultados de las decisiones de riesgo



El modelo `analytics.gold\_risk\_metrics` consolida las decisiones registradas por canal, nivel de riesgo y acción.



\### 5.1 Distribución observada



| Canal | Nivel de riesgo | Decisión | Cantidad |

|---|---|---|---:|

| CARD | HIGH | CHALLENGE | 43 |

| CARD | MEDIUM | REVIEW | 61 |

| CARD | LOW | APPROVE | 4,451 |

| DIGITAL | CRITICAL | BLOCK | 7 |

| DIGITAL | LOW | APPROVE | 1,690 |

| DIGITAL | MEDIUM | REVIEW | 200 |

| TRANSFER | LOW | APPROVE | 2,793 |

| TRANSFER | MEDIUM | REVIEW | 24 |



\### 5.2 Interpretación



Los resultados muestran que el motor de riesgo produce diferentes acciones según las señales evaluadas y las reglas activadas.



Las decisiones disponibles permiten distinguir entre:



\- APPROVE: aprobación.

\- REVIEW: revisión.

\- CHALLENGE: desafío o validación adicional.

\- BLOCK: bloqueo simulado.



Estas acciones forman parte de la lógica de decisión del entorno de demostración. No ejecutan bloqueos ni intervenciones sobre sistemas bancarios reales.



\## 6. Evaluación retrospectiva de fraude



El modelo `analytics.gold\_fraud\_evaluation` compara las etiquetas sintéticas de fraude de las transacciones con las decisiones registradas.



Los resultados documentados son:



| Indicador | CARD | DIGITAL | TRANSFER |

|---|---:|---:|---:|

| Transacciones | 5,306 | 2,028 | 3,092 |

| Etiquetas positivas de fraude | 885 | 313 | 467 |

| Registros asociados a decisiones | 5,283 | 2,027 | 3,088 |

| Operaciones señaladas | 511 | 318 | 105 |

| True Positives (TP) | 500 | 313 | 103 |

| False Positives (FP) | 11 | 5 | 2 |

| False Negatives (FN) | 385 | 0 | 364 |

| True Negatives (TN) | 4,410 | 1,710 | 2,623 |

| Precision | 97.85% | 98.43% | 98.10% |

| Recall | 56.50% | 100.00% | 22.06% |

| Accuracy | 92.54% | 99.75% | 88.16% |



\### 6.1 Lectura de los indicadores



\*\*Precision\*\*



Representa la proporción de operaciones señaladas que coinciden con las etiquetas positivas de fraude dentro de la metodología de evaluación utilizada.



\*\*Recall\*\*



Representa la proporción de etiquetas positivas de fraude que fueron identificadas por las decisiones consideradas en la evaluación.



\*\*Accuracy\*\*



Representa la proporción de resultados clasificados correctamente dentro de la asociación retrospectiva realizada.



\### 6.2 Interpretación por canal



\- \*\*CARD:\*\* presenta una precisión de 97.85% y un recall de 56.50%. La evaluación muestra operaciones positivas que no fueron identificadas.

\- \*\*DIGITAL:\*\* presenta una precisión de 98.43% y un recall de 100% en el snapshot evaluado.

\- \*\*TRANSFER:\*\* presenta una precisión de 98.10% y un recall de 22.06%, lo que evidencia una proporción importante de etiquetas positivas no identificadas.



Estos resultados permiten discutir el equilibrio entre detección y falsos positivos, así como las diferencias de comportamiento entre canales.



\### 6.3 Limitación metodológica importante



La evaluación Gold utiliza una asociación retrospectiva entre transacciones y decisiones mediante cliente, canal y ventana temporal.



Por tanto:



\- Una decisión puede asociarse a más de una transacción.

\- La asociación no representa necesariamente una clasificación independiente de cada transacción.

\- Los resultados no constituyen una evaluación de un modelo de Machine Learning.

\- Las métricas dependen de la lógica de asociación y de los datos sintéticos utilizados.



En consecuencia, estos indicadores deben presentarse como resultados de una evaluación retrospectiva de reglas y decisiones, no como métricas de precisión de un modelo predictivo bancario.



\## 7. Observabilidad con Grafana



BankShield dispone de un dashboard de operaciones y análisis de riesgo.



\*\*Dashboard:\*\* `BankShield | Risk Operations Overview`



\*\*URL local:\*\* `http://localhost:3000`



El dashboard contiene nueve paneles:



| N.º | Panel | Propósito |

|---:|---|---|

| 1 | Total risk decisions | Mostrar el total de decisiones registradas. |

| 2 | High / Critical decisions | Identificar decisiones de riesgo elevado. |

| 3 | Average risk score | Observar el score promedio de riesgo. |

| 4 | Total observed amount | Mostrar el importe transaccional observado. |

| 5 | Risk decisions over time | Visualizar la evolución temporal de decisiones. |

| 6 | Decisions by channel | Comparar decisiones entre canales. |

| 7 | Gold - Transactions by Channel | Consultar agregaciones transaccionales por canal. |

| 8 | Gold - Fraud Detection Effectiveness (%) | Visualizar indicadores de evaluación retrospectiva. |

| 9 | Gold - Fraud Evaluation Outcomes | Comparar resultados de la evaluación. |



La observabilidad combina indicadores operacionales y analíticos consultados desde PostgreSQL.



El dashboard permite explorar el comportamiento del sistema y facilita la interpretación de los resultados durante una demostración técnica.



\## 8. Indicadores de valor para el negocio



Los resultados permiten demostrar capacidades relevantes para un escenario de prevención de fraude bancario:



| Necesidad de negocio | Capacidad demostrada |

|---|---|

| Visibilidad de operaciones | Agregación de transacciones por canal. |

| Identificación de actividad sospechosa | Generación y evaluación de señales de riesgo. |

| Priorización de operaciones | Clasificación mediante niveles y decisiones. |

| Seguimiento de decisiones | Persistencia de resultados en PostgreSQL. |

| Análisis retrospectivo | Comparación con etiquetas sintéticas de fraude. |

| Observabilidad | Dashboard con nueve paneles en Grafana. |

| Preparación analítica | Transformación Bronze-to-Silver y modelos Gold. |



La principal contribución de BankShield es integrar procesamiento de eventos, evaluación de riesgo y observabilidad en una arquitectura reproducible y ejecutable localmente.



\## 9. Evidencias recomendadas para el portafolio



Para presentar los resultados a reclutadores y profesionales de ingeniería de datos, se recomienda conservar evidencias visuales de los siguientes elementos:



1\. \*\*Dashboard de Grafana:\*\* captura completa de los nueve paneles.

2\. \*\*Flink Dashboard:\*\* evidencia de los trabajos de procesamiento desplegados.

3\. \*\*Kafka:\*\* evidencia de los topics utilizados por la arquitectura.

4\. \*\*PostgreSQL:\*\* consultas de las tablas operacionales y modelos Gold.

5\. \*\*Silver:\*\* archivo Parquet generado y resumen de la transformación.

6\. \*\*Estructura del repositorio:\*\* organización de producer, consumers, risk engine, Flink, transformations y scripts.



Las capturas deben corresponder a ejecuciones reales del entorno y no deben modificarse para aparentar resultados diferentes.



\## 10. Alcance y limitaciones de los resultados



Los resultados documentados tienen las siguientes limitaciones:



\- Los datos son sintéticos.

\- Los snapshots corresponden a ejecuciones concretas.

\- La evaluación de fraude es retrospectiva y utiliza una asociación temporal.

\- No se ha demostrado una clasificación independiente por transacción.

\- No se ha implementado ni validado un modelo de Machine Learning.

\- No se han establecido métricas verificadas de latencia end-to-end o throughput de producción.

\- No se ha demostrado una garantía Exactly-Once integral.

\- No se dispone de evidencia de operación bajo alta disponibilidad o carga bancaria real.



Estas limitaciones forman parte del alcance actual del proyecto y deben comunicarse con transparencia.



\## 11. Oportunidades de evolución



Las siguientes mejoras pueden considerarse para futuras versiones:



\- Mejorar la metodología de asociación entre decisiones y transacciones.

\- Incorporar un conjunto de evaluación independiente y reproducible.

\- Medir latencia y throughput mediante pruebas controladas.

\- Ampliar las métricas de calidad y trazabilidad.

\- Incorporar pruebas de recuperación y tolerancia a fallos.

\- Evaluar modelos de Machine Learning cuando exista un conjunto de datos y una metodología de validación adecuados.



Estas oportunidades no deben presentarse como funcionalidades actualmente implementadas.



\## 12. Conclusión ejecutiva



BankShield demuestra la integración de una arquitectura local de ingeniería de datos orientada al procesamiento de transacciones financieras y al análisis de riesgo.



El proyecto incorpora Kafka para la distribución de eventos, Flink SQL para el procesamiento de señales, Python para la generación y evaluación de decisiones, PostgreSQL para la persistencia y analítica, Polars para la transformación de datos y Grafana para la observabilidad.



Los resultados documentados incluyen 8,550 registros válidos en una ejecución Silver, 10,426 transacciones agregadas en el snapshot Gold y un dashboard operativo con nueve paneles.



Más allá de los indicadores individuales, el valor del proyecto reside en demostrar la integración de componentes de streaming, procesamiento de datos, reglas de negocio, persistencia y analítica en una solución reproducible, modular y orientada a un problema empresarial concreto.



\*\*BANKSHIELD — Real-Time Banking Fraud Detection \& Risk Analytics\*\*



\*An Open-Source, Zero-Java Streaming Platform for Financial Transaction Intelligence.\*

