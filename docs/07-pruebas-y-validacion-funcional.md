\# BANKSHIELD — Entregable 07

\# Pruebas y validación funcional



\## 1. Propósito



Este documento define el enfoque de pruebas y validación funcional de BankShield.



Su finalidad es describir cómo se comprueba la integración de los componentes, cómo se valida el procesamiento de transacciones y decisiones de riesgo, y qué evidencias permiten demostrar el funcionamiento de la plataforma.



El alcance contempla pruebas funcionales, integración, persistencia, transformación analítica y observabilidad.



No se considera una certificación de producción bancaria ni una prueba formal de rendimiento a escala.



\## 2. Alcance de validación



La validación cubre los siguientes componentes:



| Componente | Responsabilidad |

|---|---|

| Transaction Producer | Generar transacciones sintéticas. |

| Kafka | Distribuir eventos entre componentes. |

| Flink SQL | Procesar eventos y generar señales de riesgo. |

| Risk Engine | Evaluar señales mediante reglas y producir decisiones. |

| Transaction Writer | Persistir transacciones en PostgreSQL. |

| Decision Writer | Persistir decisiones de riesgo en PostgreSQL. |

| Bronze Writer | Conservar eventos en archivos JSONL. |

| Polars | Transformar datos Bronze hacia Silver Parquet. |

| PostgreSQL Gold | Construir agregaciones analíticas. |

| Grafana | Visualizar indicadores operacionales y analíticos. |



\## 3. Estrategia de pruebas



La estrategia se organiza en cinco niveles:



\### 3.1 Pruebas unitarias



Verifican comportamientos aislados de componentes Python.



El proyecto dispone de:



`tests/test\_risk\_engine.py`



Este archivo contiene las pruebas orientadas a la lógica del motor de riesgo.



La existencia del archivo no debe interpretarse como evidencia de cobertura completa de todas las reglas, escenarios y condiciones posibles.



\### 3.2 Pruebas de integración



Verifican la interacción entre componentes:



\- Producer y Kafka.

\- Kafka y Flink SQL.

\- Flink y Risk Engine.

\- Consumers y PostgreSQL.

\- Bronze Writer y almacenamiento local.

\- Bronze y Silver mediante Polars.

\- PostgreSQL y Grafana.



\### 3.3 Pruebas de persistencia



Comprueban que los registros generados por los componentes de escritura estén disponibles en las tablas correspondientes.



Tablas operacionales principales:



\- `core.transactions`

\- `risk.decisions`



Modelos analíticos:



\- `analytics.gold\_transaction\_metrics`

\- `analytics.gold\_risk\_metrics`

\- `analytics.gold\_fraud\_evaluation`



\### 3.4 Pruebas de transformación



Comprueban que el proceso Bronze-to-Silver pueda leer los archivos de entrada, transformar los registros y generar un archivo Parquet.



La ejecución documentada de Silver produjo:



\- 8,550 filas procesadas.

\- 8,550 filas válidas.

\- 0 filas inválidas.

\- 25 columnas.

\- Un archivo Parquet de 486,122 bytes.



Estos resultados corresponden a una ejecución concreta.



\### 3.5 Pruebas de observabilidad



Comprueban que Grafana pueda consultar PostgreSQL y presentar los indicadores configurados.



El dashboard de BankShield contiene nueve paneles y utiliza el datasource `bankshield-postgres`.



\## 4. Matriz de validación funcional



La siguiente matriz establece los escenarios relevantes para la validación.



| ID | Escenario | Resultado esperado |

|---|---|---|

| TC-001 | Generación de transacciones | El Producer genera eventos sintéticos. |

| TC-002 | Publicación en Kafka | Los eventos se distribuyen mediante el topic transaccional. |

| TC-003 | Procesamiento Flink | Se procesan eventos y se generan señales de riesgo. |

| TC-004 | Evaluación de señales | El Risk Engine evalúa las señales recibidas. |

| TC-005 | Publicación de decisiones | Las decisiones se publican en el topic correspondiente. |

| TC-006 | Persistencia transaccional | Las transacciones se almacenan en PostgreSQL. |

| TC-007 | Persistencia de decisiones | Las decisiones se almacenan en PostgreSQL. |

| TC-008 | Captura Bronze | Los eventos se conservan en archivos JSONL. |

| TC-009 | Transformación Silver | Los datos Bronze se transforman a Parquet. |

| TC-010 | Construcción Gold | Se generan agregaciones analíticas en PostgreSQL. |

| TC-011 | Dashboard | Grafana presenta los indicadores configurados. |

| TC-012 | Healthcheck | El script permite revisar el estado de los componentes. |



La matriz define el comportamiento esperado. No implica que todos los casos hayan sido ejecutados como pruebas automatizadas independientes.



\## 5. Evidencias de validación disponibles



Las siguientes evidencias proceden de las ejecuciones y comprobaciones realizadas durante el desarrollo.



| Área | Evidencia disponible |

|---|---|

| Kafka | Topics utilizados por la arquitectura. |

| Flink | Jobs de procesamiento desplegados y observados. |

| Risk Engine | Implementación Python y archivo de pruebas. |

| PostgreSQL | Tablas operacionales y modelos Gold. |

| Bronze | Archivos JSONL con metadatos de ingesta. |

| Silver | Ejecución documentada con 8,550 registros válidos. |

| Gold | Snapshot con 10,426 transacciones agregadas. |

| Grafana | Dashboard con nueve paneles, confirmado visualmente. |

| Automatización | Scripts PowerShell de inicio, parada, healthcheck y transformación Silver. |



\## 6. Validación de reglas de riesgo



El motor de riesgo utiliza reglas identificadas como FR-001 a FR-004:



\- FR-001: Velocity Fraud.

\- FR-002: Card Testing.

\- FR-003: Account Takeover.

\- FR-004: Unusual Amount.



Las reglas producen señales y decisiones explicables dentro del entorno sintético.



Las pruebas del motor deben considerar:



1\. Evaluación de señales recibidas.

2\. Cálculo del score de riesgo.

3\. Clasificación del nivel de riesgo.

4\. Identificación de reglas activadas.

5\. Generación de la explicación de la decisión.

6\. Publicación del resultado.



Las reglas FR-005 a FR-010 forman parte de la evolución funcional prevista y no deben considerarse implementadas en la versión actual sin evidencia adicional.



\## 7. Validación de persistencia y analítica



La persistencia se realiza mediante consumidores independientes.



El flujo operacional permite almacenar transacciones y decisiones en PostgreSQL.



Posteriormente, los modelos Gold consolidan información para análisis por canal, nivel de riesgo y decisión.



La validación de esta capa debe distinguir entre:



\- Existencia de registros operacionales.

\- Ejecución de consultas de agregación.

\- Consistencia entre datos de origen y resultados agregados.

\- Actualización de los modelos analíticos.



Los resultados Gold documentados corresponden a un snapshot y no constituyen una garantía de actualización continua.



\## 8. Validación de observabilidad



El dashboard `BankShield | Risk Operations Overview` permite consultar:



\- Total de decisiones.

\- Decisiones de riesgo alto y crítico.

\- Score promedio.

\- Importe observado.

\- Evolución temporal de decisiones.

\- Distribución por canal.

\- Indicadores Gold de transacciones.

\- Efectividad retrospectiva de detección.

\- Resultados de evaluación.



La validación visual de los nueve paneles fue realizada durante el desarrollo.



La presencia de paneles no implica por sí sola que exista monitorización de SLA, alertas productivas o seguimiento de infraestructura de alta disponibilidad.



\## 9. Pruebas adicionales pendientes



Para una validación más completa, se identifican los siguientes escenarios de evolución:



| ID | Prueba pendiente | Objetivo |

|---|---|---|

| PT-001 | Prueba de carga | Medir throughput bajo carga controlada. |

| PT-002 | Medición de latencia | Medir latencia entre generación y persistencia. |

| PT-003 | Reinicio de componentes | Evaluar comportamiento después de interrupciones. |

| PT-004 | Duplicación de eventos | Evaluar el tratamiento de mensajes repetidos. |

| PT-005 | Recuperación de consumidores | Comprobar continuidad después de reinicios. |

| PT-006 | Fallos de PostgreSQL | Evaluar el comportamiento ante indisponibilidad de la base de datos. |

| PT-007 | Integridad de agregaciones | Comparar resultados Gold con sus fuentes operacionales. |

| PT-008 | Pruebas de volumen histórico | Evaluar transformación Silver con mayores volúmenes. |



Estas pruebas se consideran trabajo futuro. No se presentan como resultados obtenidos.



\## 10. Límites de las garantías técnicas



La arquitectura incluye mecanismos de procesamiento y persistencia, pero deben evitarse afirmaciones que excedan las evidencias disponibles.



En particular:



\- No se ha demostrado Exactly-Once end-to-end.

\- No se ha certificado una estrategia integral de recuperación.

\- No se ha medido throughput de producción.

\- No se ha establecido una latencia end-to-end garantizada.

\- No se ha demostrado alta disponibilidad.

\- La existencia del topic `bank.dlq.v1` no demuestra que todos los errores se enruten automáticamente.

\- La observación de checkpoints de Flink no demuestra por sí sola recuperación correcta de cada evento.



Estas restricciones delimitan el alcance técnico de la versión actual.



\## 11. Criterios de aceptación del proyecto



La versión documentada de BankShield puede considerarse funcionalmente demostrable cuando se dispone de evidencia de:



1\. Arquitectura y componentes identificados.

2\. Generación de transacciones sintéticas.

3\. Topics Kafka definidos para los flujos principales.

4\. Procesamiento de señales mediante Flink SQL.

5\. Evaluación de riesgo mediante Python.

6\. Persistencia de transacciones y decisiones.

7\. Captura Bronze y transformación Silver.

8\. Construcción de modelos analíticos Gold.

9\. Dashboard Grafana con nueve paneles.

10\. Documentación de alcance, resultados y limitaciones.



Estos criterios describen la capacidad demostrada del proyecto, no una certificación de producción.



\## 12. Conclusión



BankShield integra componentes de streaming, procesamiento de eventos, reglas de riesgo, persistencia y analítica en una plataforma local reproducible.



La validación realizada permite documentar el funcionamiento de sus principales componentes y presentar evidencias concretas de procesamiento, transformación y observabilidad.



La separación entre capacidades verificadas y pruebas pendientes proporciona una visión técnicamente honesta del estado del proyecto.



El resultado es una plataforma demostrativa de ingeniería de datos orientada a un problema financiero, con una arquitectura modular y una base clara para futuras mejoras.



\*\*BANKSHIELD — Real-Time Banking Fraud Detection \& Risk Analytics\*\*



\*An Open-Source, Zero-Java Streaming Platform for Financial Transaction Intelligence.\*

