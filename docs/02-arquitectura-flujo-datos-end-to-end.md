\# BANKSHIELD



\# Entregable 02 — Arquitectura y flujo de datos End-to-End



\*\*Proyecto:\*\* BANKSHIELD — Real-Time Banking Fraud Detection \& Risk Analytics



\*\*Versión:\*\* 1.0  

\*\*Tipo de documento:\*\* Diseño de arquitectura y descripción del flujo de datos  

\*\*Modalidad:\*\* Plataforma local basada en datos sintéticos.



\---



\## 1. Propósito del documento



Este documento describe la arquitectura de procesamiento de datos de BankShield y el recorrido de los eventos desde su generación hasta su almacenamiento, transformación y visualización.



La arquitectura se divide en dos rutas complementarias:



\- \*\*Hot Path:\*\* procesamiento de eventos y evaluación de señales de riesgo en tiempo real.

\- \*\*Cold Path:\*\* conservación histórica, transformación batch y generación de información analítica.



Ambas rutas utilizan los eventos financieros como origen, pero tienen responsabilidades y mecanismos de procesamiento diferentes.



\## 2. Visión general de la arquitectura



BankShield implementa una arquitectura de streaming desacoplada mediante Apache Kafka.



Los componentes principales son:



1\. Transaction Producer.

2\. Apache Kafka.

3\. Apache Flink SQL.

4\. Risk Engine.

5\. PostgreSQL.

6\. Bronze Writer.

7\. Polars.

8\. Parquet.

9\. SQL Gold Transformations.

10\. Grafana.



La arquitectura permite separar la generación de eventos, el procesamiento de señales, la evaluación de riesgo, la persistencia operacional y la construcción de indicadores analíticos.



\## 3. Flujo principal: Hot Path



\### 3.1 Generación de transacciones



\*\*Componente:\*\* Transaction Producer  

\*\*Tecnología:\*\* Python



El productor genera transacciones bancarias sintéticas que representan operaciones financieras realizadas a través de distintos canales.



Los eventos contienen información como:



\- Identificador de transacción.

\- Identificador de cliente.

\- Identificador de cuenta.

\- Canal de operación.

\- Tipo de transacción.

\- Importe y moneda.

\- Información geográfica.

\- Fecha y hora del evento.

\- Estado de la transacción.

\- Etiqueta sintética de fraude.



Los eventos se publican en el topic:



`bank.transactions.v1`



\### 3.2 Distribución mediante Kafka



\*\*Componente:\*\* Apache Kafka  

\*\*Tecnología:\*\* Kafka 3.8.0 en modo KRaft.



Kafka funciona como la capa de mensajería que desacopla a los productores de los consumidores.



El topic `bank.transactions.v1` distribuye los eventos hacia los componentes que necesitan procesarlos:



\- Flink SQL para procesamiento de streaming.

\- Transaction Writer para persistencia operacional.

\- Bronze Writer para conservación histórica.



Esta separación permite que diferentes consumidores trabajen independientemente sobre el flujo de eventos.



\### 3.3 Procesamiento mediante Flink SQL



\*\*Componente:\*\* Flink JobManager y TaskManager  

\*\*Tecnología:\*\* Apache Flink SQL.



Flink procesa los eventos utilizando semántica temporal y agregaciones sobre ventanas.



La configuración observada incluye:



\- Event Time.

\- Watermark de 5 segundos.

\- Ventanas TUMBLE de 10 segundos.



El procesamiento permite identificar patrones asociados con comportamientos transaccionales sospechosos.



Entre las señales contempladas se encuentran:



\- Velocidad elevada de transacciones.

\- Importes elevados.

\- Concentración de rechazos.

\- Actividad compatible con apropiación de cuentas.



Las señales resultantes se publican en:



`bank.risk-signals.v1`



\### 3.4 Evaluación mediante Risk Engine



\*\*Componente:\*\* Risk Engine  

\*\*Tecnología:\*\* Python.



El Risk Engine consume las señales generadas por Flink y aplica reglas de evaluación de riesgo.



Sus responsabilidades son:



\- Interpretar las señales recibidas.

\- Evaluar condiciones definidas por las reglas de negocio.

\- Calcular un score de riesgo.

\- Determinar el nivel de riesgo.

\- Generar una decisión explicable.

\- Registrar las reglas activadas.



El resultado se publica en:



`bank.decisions.v1`



Las decisiones contempladas son:



\- APPROVE.

\- REVIEW.

\- CHALLENGE.

\- BLOCK.



El motor constituye una simulación técnica de evaluación de riesgo. No ejecuta autorizaciones ni bloqueos sobre operaciones bancarias reales.



\### 3.5 Persistencia operacional



Los eventos y las decisiones se almacenan mediante consumidores independientes.



| Componente | Topic de entrada | Tabla de destino |

|---|---|---|

| Transaction Writer | `bank.transactions.v1` | `core.transactions` |

| Decision Writer | `bank.decisions.v1` | `risk.decisions` |



La persistencia en PostgreSQL permite consultar tanto la actividad transaccional como las decisiones generadas por el motor de riesgo.



\## 4. Flujo secundario: Cold Path



\### 4.1 Captura histórica Bronze



\*\*Componente:\*\* Bronze Writer  

\*\*Tecnología:\*\* Python.



Bronze Writer consume los eventos del topic:



`bank.transactions.v1`



Los registros se almacenan en archivos JSONL mediante una estrategia de conservación histórica.



Cada registro incorpora información de trazabilidad, incluyendo:



\- Topic de origen.

\- Partition.

\- Offset.

\- Timestamp de Kafka.

\- Fecha y hora de ingesta.

\- Payload original del evento.



La capa Bronze permite conservar los eventos recibidos para su procesamiento posterior.



\### 4.2 Transformación Silver



\*\*Componente:\*\* Silver Transformation  

\*\*Tecnología:\*\* Polars.



El procesamiento Silver utiliza los archivos Bronze como fuente de datos.



El flujo contempla:



1\. Lectura de archivos JSONL.

2\. Interpretación de los registros.

3\. Normalización y transformación de campos.

4\. Aplicación de validaciones de calidad.

5\. Preparación de la estructura analítica.

6\. Escritura en formato Parquet.



Archivo de salida:



`data/silver/bank\_transactions\_silver.parquet`



Silver proporciona una representación estructurada de los eventos históricos.



\### 4.3 Construcción de modelos Gold



\*\*Componente:\*\* Gold SQL Transformations  

\*\*Tecnología:\*\* PostgreSQL SQL.



La capa Gold se construye a partir de las tablas operacionales de PostgreSQL.



El proceso de actualización implementado utiliza una estrategia de reconstrucción completa mediante TRUNCATE e INSERT, seguida de COMMIT.



Los modelos son:



| Modelo | Granularidad | Propósito |

|---|---|---|

| `gold\_transaction\_metrics` | Día, canal, tipo y moneda | Métricas transaccionales |

| `gold\_risk\_metrics` | Día, canal, nivel y decisión | Indicadores de riesgo |

| `gold\_fraud\_evaluation` | Día y canal | Evaluación retrospectiva |



Es importante distinguir que Gold no se alimenta directamente del archivo Silver. Su fuente son las tablas operacionales de PostgreSQL.



\## 5. Flujo de datos consolidado



\### Hot Path



1\. Transaction Producer.

2\. Kafka: `bank.transactions.v1`.

3\. Flink SQL.

4\. Kafka: `bank.risk-signals.v1`.

5\. Risk Engine.

6\. Kafka: `bank.decisions.v1`.

7\. Decision Writer.

8\. PostgreSQL: `risk.decisions`.



En paralelo, Transaction Writer consume las transacciones originales y las persiste en `core.transactions`.



\### Cold Path



1\. Kafka: `bank.transactions.v1`.

2\. Bronze Writer.

3\. Archivos JSONL.

4\. Polars.

5\. Archivo Parquet Silver.

6\. PostgreSQL: tablas operacionales.

7\. Transformaciones SQL.

8\. Modelos Gold.



\### Observabilidad



Grafana consulta PostgreSQL para presentar indicadores operacionales y analíticos.



\## 6. Topics y responsabilidades



| Topic | Productor | Consumidores o destino |

|---|---|---|

| `bank.transactions.v1` | Transaction Producer | Flink, Transaction Writer y Bronze Writer |

| `bank.risk-signals.v1` | Flink SQL | Risk Engine |

| `bank.decisions.v1` | Risk Engine | Decision Writer |

| `bank.dlq.v1` | Destinado al tratamiento de errores | Estrategia automática de enrutamiento no verificada |



La existencia de un topic DLQ no implica que todos los errores estén siendo enviados automáticamente a él.



\## 7. Modelo de persistencia



PostgreSQL organiza los datos en cuatro esquemas:



| Esquema | Responsabilidad |

|---|---|

| `core` | Información de transacciones |

| `risk` | Resultados de evaluación de riesgo |

| `analytics` | Modelos analíticos |

| `audit` | Información de auditoría y offsets |



Las principales tablas utilizadas por la arquitectura son:



\- `core.transactions`

\- `risk.decisions`

\- `audit.kafka\_offsets`

\- `analytics.gold\_transaction\_metrics`

\- `analytics.gold\_risk\_metrics`

\- `analytics.gold\_fraud\_evaluation`



\## 8. Observabilidad y consumo analítico



Grafana actúa como capa de visualización.



El dashboard `BankShield | Risk Operations Overview` integra indicadores procedentes de PostgreSQL.



Sus nueve paneles permiten consultar:



\- Volumen de decisiones.

\- Decisiones de riesgo alto y crítico.

\- Score promedio.

\- Importe observado.

\- Evolución temporal de decisiones.

\- Distribución por canal.

\- Métricas transaccionales Gold.

\- Efectividad retrospectiva de detección.

\- Resultados de evaluación Gold.



La visualización permite relacionar el comportamiento operacional con los resultados analíticos.



\## 9. Separación de responsabilidades



La arquitectura mantiene una separación funcional entre sus componentes:



| Capa | Responsabilidad principal |

|---|---|

| Ingesta | Generar eventos financieros sintéticos |

| Mensajería | Distribuir eventos mediante Kafka |

| Streaming | Identificar patrones y producir señales |

| Evaluación | Aplicar reglas y generar decisiones |

| Persistencia | Almacenar transacciones y decisiones |

| Bronze | Conservar eventos históricos |

| Silver | Transformar y estructurar datos |

| Gold | Construir indicadores agregados |

| Observabilidad | Visualizar métricas e indicadores |



Esta separación facilita la comprensión del flujo y reduce el acoplamiento entre responsabilidades.



\## 10. Consideraciones técnicas y limitaciones



La arquitectura documentada corresponde a una implementación local y experimental.



Se deben considerar las siguientes limitaciones:



\- Los datos utilizados son sintéticos.

\- El procesamiento se ejecuta en infraestructura local.

\- No existe integración con entidades bancarias.

\- No se realizan bloqueos reales de transacciones.

\- No se ha demostrado una garantía Exactly-Once de extremo a extremo.

\- La existencia de checkpoints de Flink no demuestra por sí sola una recuperación integral de todos los componentes.

\- La estrategia de reconstrucción Gold utiliza una operación de actualización completa.

\- No se han establecido métricas de throughput o latencia de producción.

\- La evaluación Gold es retrospectiva y no equivale a una clasificación independiente por transacción.



Estas consideraciones delimitan el alcance de las capacidades demostradas.



\## 11. Conclusión



BankShield implementa un flujo de datos de extremo a extremo que combina procesamiento de streaming y procesamiento histórico.



El Hot Path permite generar señales y decisiones de riesgo mediante Kafka, Flink SQL y Python.



El Cold Path conserva eventos históricos, los transforma con Polars y Parquet y construye modelos analíticos mediante SQL sobre PostgreSQL.



Finalmente, Grafana integra indicadores operacionales y analíticos para facilitar la supervisión de la plataforma.



Esta arquitectura demuestra la integración práctica de tecnologías de Data Engineering en un escenario financiero de procesamiento de eventos y análisis de riesgo.



\---



\*\*BANKSHIELD\*\*  

\*Real-Time Banking Fraud Detection \& Risk Analytics\*



\*\*Documento:\*\* Entregable 02 — Arquitectura y flujo de datos End-to-End  

\*\*Versión:\*\* 1.0

