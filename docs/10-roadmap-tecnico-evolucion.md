\# BANKSHIELD — Entregable 10

\# Roadmap técnico y evolución del producto



\## 1. Propósito



Este documento define la dirección de evolución de BankShield y establece prioridades para futuras versiones.



El objetivo es identificar mejoras que aporten valor técnico y de negocio, manteniendo una arquitectura coherente con el propósito del proyecto: demostrar ingeniería de datos aplicada al procesamiento de transacciones financieras, detección de fraude y análisis de riesgo.



El roadmap diferencia las capacidades implementadas de las oportunidades futuras.



No representa un compromiso de implementación ni implica que las funcionalidades propuestas estén disponibles actualmente.



\## 2. Visión del producto



BankShield busca demostrar cómo una plataforma de datos puede integrar:



\- Ingesta de transacciones financieras.

\- Procesamiento de eventos.

\- Generación de señales de riesgo.

\- Evaluación mediante reglas de negocio.

\- Persistencia operacional.

\- Transformación analítica.

\- Observabilidad de indicadores.



La visión es evolucionar desde una plataforma demostrativa local hacia una solución de referencia técnicamente más robusta, medible y reproducible.



El proyecto mantiene como principios:



1\. Arquitectura modular.

2\. Procesamiento orientado a eventos.

3\. Separación entre procesamiento operacional y analítico.

4\. Decisiones explicables.

5\. Trazabilidad de los datos.

6\. Uso responsable de tecnologías open source.

7\. Evidencia verificable de resultados.



\## 3. Estado actual de BankShield



La versión documentada dispone de las siguientes capacidades:



| Dominio | Capacidad actual |

|---|---|

| Ingesta | Generación de transacciones sintéticas con Python. |

| Streaming | Distribución de eventos mediante Kafka. |

| Procesamiento | Procesamiento de señales mediante Flink SQL. |

| Riesgo | Motor Python basado en reglas. |

| Decisiones | Publicación de decisiones en Kafka. |

| Persistencia | PostgreSQL para transacciones y decisiones. |

| Bronze | Captura de eventos en archivos JSONL. |

| Silver | Transformación por lotes con Polars y Parquet. |

| Gold | Agregaciones analíticas mediante SQL. |

| Observabilidad | Dashboard Grafana con nueve paneles. |

| Operación | Scripts PowerShell para inicio, parada y healthcheck. |



Esta tabla representa el alcance implementado y documentado, no una certificación de producción.



\## 4. Principios de priorización



Las mejoras futuras deben evaluarse según cuatro criterios:



\- \*\*Valor de negocio:\*\* cuánto contribuyen a la detección y análisis del fraude.

\- \*\*Valor técnico:\*\* cuánto mejoran la calidad, confiabilidad o mantenibilidad.

\- \*\*Demostrabilidad:\*\* si pueden validarse mediante pruebas y evidencias.

\- \*\*Esfuerzo:\*\* cuánto trabajo adicional requieren frente al beneficio esperado.



La prioridad no debe depender de incorporar herramientas nuevas, sino de resolver limitaciones concretas.



\## 5. Roadmap por prioridades



\### P0 — Consolidación y calidad de la versión actual



\*\*Objetivo:\*\* fortalecer la confiabilidad y la demostrabilidad de BankShield sin cambiar su arquitectura principal.



Iniciativas:



\- Consolidar documentación técnica y ejecutiva.

\- Revisar consistencia entre README y documentación.

\- Formalizar pruebas del motor de riesgo.

\- Mejorar la metodología de evaluación retrospectiva.

\- Verificar integridad de las agregaciones Gold.

\- Documentar procedimientos reproducibles de inicio y parada.

\- Incorporar evidencias visuales de la plataforma.

\- Revisar configuración y archivos excluidos del repositorio.



\*\*Resultado esperado:\*\* una versión estable, documentada y fácil de presentar.



\### P1 — Observabilidad y confiabilidad operacional



\*\*Objetivo:\*\* mejorar la capacidad de diagnosticar y evaluar el comportamiento de la plataforma.



Iniciativas:



\- Medición de latencia end-to-end.

\- Medición de throughput bajo carga controlada.

\- Validación del comportamiento ante duplicados.

\- Pruebas de reinicio de consumidores.

\- Pruebas de recuperación después de interrupciones.

\- Indicadores adicionales de calidad de datos.

\- Validación de consistencia entre Bronze, Silver y las fuentes operacionales.



\*\*Resultado esperado:\*\* mayor evidencia sobre confiabilidad, rendimiento y comportamiento operacional.



\### P2 — Evolución del motor de riesgo



\*\*Objetivo:\*\* ampliar la capacidad de análisis y detección mediante reglas explicables.



Iniciativas:



\- Ampliar el catálogo de reglas.

\- Incorporar evaluación de beneficiarios sospechosos.

\- Analizar anomalías geográficas.

\- Evaluar patrones de estructuración de transacciones.

\- Mejorar la explicación de decisiones.

\- Versionar reglas y umbrales.

\- Crear escenarios de prueba para cada regla.



\*\*Resultado esperado:\*\* un motor de riesgo más completo, trazable y evaluable.



\### P3 — Analítica avanzada y Machine Learning



\*\*Objetivo:\*\* explorar modelos predictivos cuando exista una metodología de evaluación adecuada.



Iniciativas:



\- Definir un dataset de entrenamiento independiente.

\- Diseñar una estrategia de validación temporal.

\- Comparar reglas de negocio con modelos predictivos.

\- Evaluar Isolation Forest u otros modelos apropiados.

\- Medir precision, recall, F1 y PR-AUC.

\- Gestionar versiones de modelos y experimentos.

\- Evaluar el comportamiento ante cambios en los patrones de fraude.



\*\*Resultado esperado:\*\* una extensión analítica que complemente las reglas sin reemplazar automáticamente las decisiones explicables.



Esta fase es futura. BankShield no dispone actualmente de un modelo de Machine Learning validado e integrado en el flujo online.



\## 6. Roadmap tecnológico



La evolución debe mantener una relación clara entre necesidad y tecnología.



| Necesidad | Tecnología actual | Evolución posible |

|---|---|---|

| Distribución de eventos | Kafka | Fortalecer configuración y validaciones. |

| Procesamiento de señales | Flink SQL | Mejorar pruebas y métricas operacionales. |

| Motor de riesgo | Python | Ampliar reglas y evaluación. |

| Persistencia | PostgreSQL | Mejorar consistencia y procedimientos de recuperación. |

| Transformación | Polars | Mejorar validaciones y procesamiento incremental. |

| Almacenamiento analítico | Parquet | Formalizar contratos y controles de calidad. |

| Observabilidad | Grafana | Ampliar indicadores y alertas verificables. |



No se propone incorporar plataformas adicionales sin una necesidad funcional o técnica demostrable.



\## 7. Indicadores para medir la evolución



Las siguientes métricas permitirían evaluar futuras mejoras:



| Indicador | Propósito |

|---|---|

| Throughput | Medir eventos procesados por unidad de tiempo. |

| End-to-end latency | Medir el tiempo desde la generación hasta la persistencia de una decisión. |

| Error rate | Medir errores durante el procesamiento. |

| Duplicate rate | Identificar eventos duplicados. |

| Data quality rate | Evaluar la calidad de los registros. |

| Recovery time | Medir el tiempo necesario para recuperar componentes. |

| Precision | Evaluar la proporción de positivos identificados correctamente. |

| Recall | Evaluar la proporción de positivos detectados. |

| PR-AUC | Evaluar el comportamiento del modelo frente a clases desbalanceadas, cuando exista un modelo validado. |



Los indicadores de rendimiento y recuperación deben medirse mediante pruebas controladas antes de publicar valores.



\## 8. Riesgos de evolución



| Riesgo | Consecuencia | Mitigación |

|---|---|---|

| Incorporar tecnologías sin necesidad | Mayor complejidad | Priorizar necesidades concretas. |

| Ampliar reglas sin pruebas | Decisiones inconsistentes | Crear escenarios de validación. |

| Evaluación incorrecta del fraude | Métricas engañosas | Definir una metodología independiente. |

| Cambios frecuentes de arquitectura | Inestabilidad | Mantener una arquitectura base. |

| Falta de evidencias | Menor credibilidad | Documentar resultados verificables. |

| Dependencia de servicios de pago | Dificultad para reproducir | Priorizar ejecución local. |



\## 9. Criterios para considerar una nueva versión



Una nueva versión de BankShield

