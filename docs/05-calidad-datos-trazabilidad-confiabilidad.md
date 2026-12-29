\# BANKSHIELD



\# Entregable 05 — Calidad de datos, trazabilidad y confiabilidad operacional



\*\*Proyecto:\*\* BANKSHIELD — Real-Time Banking Fraud Detection \& Risk Analytics



\*\*Versión:\*\* 1.0  

\*\*Tipo de documento:\*\* Calidad de datos, trazabilidad y operación  

\*\*Modalidad:\*\* Plataforma local basada en datos sintéticos.



\---



\## 1. Propósito del documento



Este documento describe los mecanismos de calidad de datos, trazabilidad y supervisión operacional implementados en BankShield.



El objetivo es explicar cómo la plataforma conserva información de origen, transforma registros históricos, persiste eventos y decisiones, y permite supervisar el funcionamiento de sus componentes.



La calidad y la confiabilidad se consideran aspectos transversales del ciclo de vida de los datos.



\## 2. Alcance de la calidad de datos



BankShield contempla controles en diferentes etapas:



| Etapa | Componente | Responsabilidad |

|---|---|---|

| Ingesta | Transaction Producer | Generación de eventos sintéticos estructurados |

| Mensajería | Kafka | Distribución de eventos |

| Procesamiento | Flink SQL | Procesamiento temporal y agregación |

| Evaluación | Risk Engine | Evaluación estructurada de señales |

| Persistencia | PostgreSQL | Almacenamiento operacional |

| Histórico | Bronze Writer | Conservación de eventos |

| Transformación | Polars | Validación y estructuración de datos |

| Analítica | SQL Gold | Construcción de indicadores |

| Observabilidad | Grafana | Supervisión de resultados |



Los controles aplicados dependen de las características de cada etapa y de las validaciones disponibles en la implementación.



\## 3. Calidad de datos en Bronze



Bronze constituye la primera capa de conservación histórica.



Los eventos proceden del topic:



`bank.transactions.v1`



El Bronze Writer almacena registros en formato JSONL y conserva metadatos asociados al origen y a la ingesta.



Entre los metadatos documentados se encuentran:



\- Topic.

\- Partition.

\- Offset.

\- Kafka timestamp.

\- Ingested at.

\- Payload original.



\### Objetivos de calidad



La conservación de estos elementos permite:



\- Mantener el contenido original recibido.

\- Identificar el origen de los eventos.

\- Facilitar investigaciones posteriores.

\- Relacionar registros con su posición dentro de Kafka.

\- Diferenciar el tiempo del evento y el momento de ingesta.



Bronze prioriza la conservación histórica y la trazabilidad del evento.



\## 4. Calidad de datos en Silver



Silver transforma los registros Bronze mediante Polars.



El procesamiento comprende:



1\. Lectura de archivos JSONL.

2\. Interpretación de registros.

3\. Normalización de campos.

4\. Transformación de estructuras.

5\. Validación de registros.

6\. Preparación del conjunto analítico.

7\. Escritura en formato Parquet.



\### Resultado de ejecución documentada



En una ejecución registrada se obtuvieron los siguientes resultados:



| Indicador | Resultado |

|---|---:|

| Filas procesadas | 8,550 |

| Filas válidas | 8,550 |

| Filas inválidas | 0 |

| Columnas | 25 |

| Tamaño del Parquet | 486,122 bytes |



Estos resultados representan una ejecución concreta del procesamiento Silver.



No deben interpretarse como una garantía de calidad para todos los archivos históricos o futuras ejecuciones.



\## 5. Calidad de datos en PostgreSQL



PostgreSQL almacena información transaccional y decisiones de riesgo.



Las principales tablas operacionales son:



\- `core.transactions`

\- `risk.decisions`



La estructura de estas tablas permite mantener campos identificadores, atributos de negocio, información temporal y datos de evaluación.



\### Aspectos relevantes



\- Identificación de eventos y transacciones.

\- Identificación de clientes y cuentas.

\- Registro de canales.

\- Almacenamiento de importes y monedas.

\- Conservación de timestamps.

\- Registro de estados transaccionales.

\- Persistencia de scores y decisiones.

\- Conservación de reglas activadas y explicaciones.



La estructura facilita consultas y análisis posteriores. No se atribuyen restricciones, claves o mecanismos de integridad adicionales sin verificar su definición física.



\## 6. Trazabilidad de eventos



La trazabilidad permite relacionar los registros históricos con su origen dentro del sistema de mensajería.



Bronze conserva metadatos como:



| Metadato | Propósito |

|---|---|

| Topic | Identificar el flujo de origen |

| Partition | Identificar la partición |

| Offset | Identificar la posición del registro |

| Kafka timestamp | Conservar la referencia temporal de Kafka |

| Ingested at | Registrar el momento de ingesta |

| Payload | Conservar el contenido del evento |



Esta información proporciona contexto para analizar el recorrido de los eventos.



También permite distinguir entre el momento en que ocurre una operación y el momento en que es recibida y almacenada por la plataforma.



\## 7. Trazabilidad de decisiones de riesgo



La tabla `risk.decisions` conserva información funcional sobre las decisiones generadas por el motor.



Entre los campos relevantes se encuentran:



\- `decision\_id`

\- `signal\_id`

\- `risk\_score`

\- `risk\_level`

\- `decision`

\- `triggered\_rules`

\- `explanation`

\- `window\_start`

\- `window\_end`

\- `rule\_version`

\- `created\_at`



Estos atributos permiten analizar el contexto de una evaluación y las condiciones que participaron en la decisión.



La trazabilidad de las decisiones es importante para la revisión posterior de resultados y la comprensión del comportamiento del motor.



\## 8. Gestión de offsets y checkpoints



BankShield incorpora mecanismos relacionados con el seguimiento del procesamiento.



En PostgreSQL se identifica la tabla:



`audit.kafka\_offsets`



Además, los jobs de Flink utilizan checkpoints en su configuración de ejecución observada.



Estos mecanismos están relacionados con el seguimiento del procesamiento y la recuperación de estado.



Sin embargo, la presencia de una tabla de offsets o de checkpoints no demuestra por sí sola que exista una garantía integral de recuperación sin pérdidas o duplicados en todos los componentes.



La confiabilidad de extremo a extremo requiere validaciones adicionales sobre consumidores, productores, persistencia y recuperación.



\## 9. Gestión de errores y Dead Letter Queue



La plataforma incluye el topic:



`bank.dlq.v1`



Su propósito es disponer de un destino para mensajes que requieren tratamiento especial.



No obstante, la existencia del topic no demuestra que todos los errores de procesamiento estén siendo redirigidos automáticamente a él.



La implementación de una estrategia completa de DLQ requiere definir y validar:



\- Condiciones de error.

\- Identificación de mensajes problemáticos.

\- Información de diagnóstico.

\- Política de reintentos.

\- Criterios de descarte o reprocesamiento.

\- Seguimiento de mensajes pendientes.



Estos aspectos deben considerarse antes de atribuir al sistema una gestión integral de errores.



\## 10. Confiabilidad operacional



BankShield utiliza Docker Compose para ejecutar sus componentes locales.



Entre los servicios principales se encuentran:



\- Kafka.

\- PostgreSQL.

\- Flink JobManager.

\- Flink TaskManager.

\- Grafana.

\- Productor y consumidores Python.



Los scripts de operación permiten realizar comprobaciones y gestionar el entorno.



Entre ellos se encuentran:



| Script | Propósito |

|---|---|

| `scripts/start\_bankshield.ps1` | Inicio del entorno |

| `scripts/healthcheck.ps1` | Comprobación del estado de los servicios |

| `scripts/run\_silver.ps1` | Ejecución de la transformación Silver |

| `scripts/stop\_bankshield.ps1` | Detención del entorno |



La supervisión del entorno facilita identificar el estado de los componentes y realizar operaciones controladas.



\## 11. Observabilidad operacional



Grafana proporciona una vista consolidada de indicadores de BankShield.



El dashboard implementado es:



`BankShield | Risk Operations Overview`



Sus nueve paneles permiten consultar:



1\. Total de decisiones de riesgo.

2\. Decisiones de riesgo alto y crítico.

3\. Score promedio.

4\. Importe observado.

5\. Evolución temporal de decisiones.

6\. Distribución de decisiones por canal.

7\. Métricas transaccionales Gold.

8\. Efectividad retrospectiva de detección.

9\. Resultados de evaluación Gold.



La observabilidad permite supervisar indicadores de actividad y resultados analíticos.



No debe confundirse con una plataforma integral de monitoreo de infraestructura o con una garantía de disponibilidad del servicio.



\## 12. Limitaciones de confiabilidad



La implementación actual es local y demostrativa.



Por tanto, no se afirma que BankShield disponga de:



\- Garantía Exactly-Once de extremo a extremo.

\- Recuperación integral ante cualquier fallo.

\- Ausencia garantizada de duplicados.

\- Ausencia garantizada de pérdida de eventos.

\- Alta disponibilidad distribuida.

\- SLA de producción.

\- Monitoreo integral de infraestructura.

\- Enrutamiento automático de todos los errores a DLQ.



Estas capacidades requieren mecanismos específicos y pruebas adicionales.



\## 13. Oportunidades de mejora



Las posibles líneas de evolución incluyen:



1\. Ampliar las validaciones de calidad de datos.

2\. Definir métricas de completitud y consistencia.

3\. Documentar contratos de datos.

4\. Fortalecer la estrategia de reprocesamiento.

5\. Validar la recuperación de consumidores.

6\. Diseñar una política de gestión de mensajes fallidos.

7\. Incorporar pruebas de resiliencia.

8\. Establecer indicadores de disponibilidad y latencia.

9\. Documentar procedimientos de recuperación operacional.



Estas mejoras representan oportunidades futuras y no funcionalidades que deban considerarse implementadas.



\## 14. Conclusión



BankShield incorpora elementos de calidad de datos, trazabilidad y observabilidad a lo largo del ciclo de procesamiento.



La conservación de metadatos en Bronze, la transformación mediante Polars, la persistencia operacional en PostgreSQL y la visualización en Grafana permiten analizar diferentes dimensiones del comportamiento de la plataforma.



La documentación explícita de las limitaciones evita atribuir garantías que no han sido demostradas.



De esta manera, BankShield presenta una arquitectura de ingeniería de datos con criterios de transparencia, trazabilidad y supervisión operacional.



\---



\*\*BANKSHIELD\*\*  

\*Real-Time Banking Fraud Detection \& Risk Analytics\*



\*\*Documento:\*\* Entregable 05 — Calidad de datos, trazabilidad y confiabilidad operacional  

\*\*Versión:\*\* 1.0

