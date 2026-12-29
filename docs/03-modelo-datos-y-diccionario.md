\# BANKSHIELD



\# Entregable 03 — Modelo de datos y diccionario de datos



\*\*Proyecto:\*\* BANKSHIELD — Real-Time Banking Fraud Detection \& Risk Analytics



\*\*Versión:\*\* 1.0  

\*\*Tipo de documento:\*\* Modelo de datos y diccionario técnico  

\*\*Motor de almacenamiento:\*\* PostgreSQL 15  

\*\*Formato analítico:\*\* JSONL y Parquet



\---



\## 1. Propósito del documento



Este documento describe la organización lógica de los datos de BankShield, sus principales estructuras de almacenamiento y el significado funcional de los campos utilizados.



El modelo permite organizar la información en cuatro dominios:



\- Core: transacciones financieras.

\- Risk: decisiones generadas por el motor de riesgo.

\- Analytics: modelos analíticos y métricas agregadas.

\- Audit: información relacionada con auditoría y offsets.



También se documentan las estructuras de almacenamiento histórico Bronze y Silver.



\## 2. Arquitectura del modelo de datos



BankShield utiliza PostgreSQL como almacenamiento operacional y analítico, complementado por archivos JSONL y Parquet.



La organización lógica es:



| Esquema | Responsabilidad | Tabla principal |

|---|---|---|

| `core` | Información transaccional | `core.transactions` |

| `risk` | Evaluación y decisiones de riesgo | `risk.decisions` |

| `analytics` | Indicadores y modelos agregados | Tablas Gold |

| `audit` | Información de auditoría y offsets | `audit.kafka\_offsets` |



La separación por esquemas permite distinguir los datos de origen, los resultados de evaluación y los indicadores analíticos.



\## 3. Modelo lógico de entidades



Las principales entidades funcionales son:



\### 3.1 Transaction



Representa una operación financiera sintética recibida por la plataforma.



Se almacena en:



`core.transactions`



\### 3.2 Risk Decision



Representa el resultado de la evaluación de una señal de riesgo por el motor Python.



Se almacena en:



`risk.decisions`



\### 3.3 Gold Analytics



Representa información agregada para análisis transaccional, supervisión del riesgo y evaluación retrospectiva.



Se almacena en el esquema:



`analytics`



\### 3.4 Audit Information



Representa información relacionada con auditoría y offsets de Kafka.



La tabla identificada es:



`audit.kafka\_offsets`



No se especifica aquí su estructura física porque su definición detallada no ha sido documentada en este entregable.



\## 4. Diccionario de datos: core.transactions



\*\*Descripción:\*\* almacena las transacciones financieras recibidas y persistidas por Transaction Writer.



| Campo | Tipo de dato | Descripción |

|---|---|---|

| `event\_id` | text | Identificador del evento |

| `transaction\_id` | text | Identificador de la transacción |

| `customer\_id` | text | Identificador del cliente |

| `account\_id` | text | Identificador de la cuenta |

| `channel` | text | Canal de operación |

| `transaction\_type` | text | Tipo de transacción |

| `amount` | numeric | Importe de la operación |

| `currency` | char | Moneda de la transacción |

| `country` | char | Código de país |

| `city` | text | Ciudad asociada a la operación |

| `event\_timestamp` | timestamptz | Fecha y hora del evento |

| `transaction\_status` | text | Estado de la transacción |

| `channel\_metadata` | jsonb | Metadatos asociados al canal |

| `ground\_truth\_is\_fraud` | smallint | Etiqueta sintética de fraude |

| `ingested\_at` | timestamptz | Fecha y hora de ingesta en PostgreSQL |



\### Consideraciones



\- `event\_timestamp` representa el tiempo del evento.

\- `ingested\_at` representa el momento de ingesta en la base de datos.

\- La distinción entre ambos campos permite analizar diferencias temporales entre generación y persistencia.

\- `channel\_metadata` permite almacenar información estructurada adicional en formato JSON.

\- `ground\_truth\_is\_fraud` corresponde a una etiqueta sintética disponible para análisis retrospectivo. No representa una señal utilizada como entrada del motor online.



\## 5. Diccionario de datos: risk.decisions



\*\*Descripción:\*\* almacena las decisiones generadas por el Risk Engine después de evaluar las señales recibidas.



| Campo | Tipo de dato | Descripción |

|---|---|---|

| `decision\_id` | text | Identificador de la decisión |

| `signal\_id` | text | Identificador de la señal evaluada |

| `customer\_id` | text | Identificador del cliente |

| `account\_id` | text | Identificador de la cuenta |

| `channel` | text | Canal asociado a la señal |

| `risk\_score` | smallint | Puntuación de riesgo |

| `risk\_level` | text | Nivel de riesgo asignado |

| `decision` | text | Resultado de la evaluación |

| `triggered\_rules` | jsonb | Reglas activadas durante la evaluación |

| `explanation` | text | Explicación de la decisión |

| `window\_start` | timestamptz | Inicio de la ventana temporal evaluada |

| `window\_end` | timestamptz | Fin de la ventana temporal evaluada |

| `transaction\_count` | bigint | Cantidad de transacciones consideradas |

| `total\_amount` | numeric | Importe agregado de las transacciones |

| `rule\_version` | text | Versión de las reglas aplicadas |

| `created\_at` | timestamptz | Fecha y hora de creación de la decisión |



\### Consideraciones



El registro de decisiones permite conservar información sobre:



\- Identificación de la señal.

\- Contexto del cliente y la cuenta.

\- Nivel y score de riesgo.

\- Resultado de la evaluación.

\- Reglas activadas.

\- Justificación de la decisión.

\- Ventana temporal evaluada.



Esta estructura proporciona trazabilidad funcional sobre los resultados del motor de riesgo.



\## 6. Diccionario de modelos Gold



Los modelos Gold se construyen mediante transformaciones SQL sobre las tablas operacionales de PostgreSQL.



\### 6.1 analytics.gold\_transaction\_metrics



\*\*Objetivo:\*\* consolidar indicadores de actividad transaccional.



\*\*Granularidad:\*\* día, canal, tipo de transacción y moneda.



Permite analizar:



\- Volumen de transacciones.

\- Importes agregados.

\- Distribución por canal.

\- Etiquetas sintéticas de fraude.

\- Indicadores de estado transaccional.



\### 6.2 analytics.gold\_risk\_metrics



\*\*Objetivo:\*\* consolidar las decisiones de riesgo.



\*\*Granularidad:\*\* día, canal, nivel de riesgo y decisión.



Permite analizar:



\- Cantidad de decisiones.

\- Distribución por nivel de riesgo.

\- Distribución por resultado.

\- Comportamiento por canal.



\### 6.3 analytics.gold\_fraud\_evaluation



\*\*Objetivo:\*\* proporcionar indicadores retrospectivos de evaluación.



\*\*Granularidad:\*\* día y canal.



Incluye métricas de evaluación como:



\- Total de transacciones consideradas.

\- Fraudes identificados en los datos sintéticos.

\- Transacciones asociadas a decisiones.

\- Verdaderos positivos (TP).

\- Falsos positivos (FP).

\- Falsos negativos (FN).

\- Verdaderos negativos (TN).

\- Precision.

\- Recall.

\- Accuracy.



\*\*Advertencia metodológica:\*\* esta evaluación utiliza asociaciones retrospectivas entre transacciones y decisiones mediante criterios temporales y de cliente/canal. Una decisión puede asociarse con más de una transacción. Por tanto, estos indicadores no representan una clasificación independiente por transacción ni una evaluación de un modelo de Machine Learning.



\## 7. Modelo de almacenamiento histórico



BankShield utiliza dos niveles de almacenamiento basados en archivos.



\### 7.1 Bronze — JSONL



\*\*Origen:\*\* topic `bank.transactions.v1`.



\*\*Componente:\*\* Bronze Writer.



Bronze conserva los eventos en formato JSON Lines.



Los registros incluyen el payload del evento y metadatos de procedencia y de ingesta, entre ellos:



\- Topic.

\- Partition.

\- Offset.

\- Kafka timestamp.

\- Ingested at.

\- Payload.



La estructura facilita conservar el contexto de origen de los eventos.



\### 7.2 Silver — Parquet



\*\*Origen:\*\* archivos Bronze.



\*\*Tecnología:\*\* Polars.



\*\*Archivo de salida:\*\*



`data/silver/bank\_transactions\_silver.parquet`



Silver contiene registros transformados y estructurados para procesamiento analítico.



En la ejecución documentada se obtuvieron:



| Indicador | Resultado |

|---|---:|

| Filas procesadas | 8,550 |

| Filas válidas | 8,550 |

| Filas inválidas | 0 |

| Columnas | 25 |

| Tamaño del archivo | 486,122 bytes |



Estos valores corresponden a una ejecución concreta y no representan necesariamente el total histórico del entorno.



\## 8. Dominios de información



El modelo de BankShield puede interpretarse mediante los siguientes dominios:



| Dominio | Entidad o estructura | Uso |

|---|---|---|

| Transaccional | `core.transactions` | Registro de operaciones |

| Riesgo | `risk.decisions` | Evaluación y decisiones |

| Analítico | `analytics.gold\_transaction\_metrics` | Métricas transaccionales |

| Analítico | `analytics.gold\_risk\_metrics` | Métricas de riesgo |

| Evaluación | `analytics.gold\_fraud\_evaluation` | Evaluación retrospectiva |

| Auditoría | `audit.kafka\_offsets` | Información de auditoría |

| Histórico | Bronze JSONL | Conservación de eventos |

| Analítico histórico | Silver Parquet | Datos transformados |



\## 9. Consideraciones de diseño



\### 9.1 Separación entre operación y analítica



Las tablas Core y Risk almacenan información operacional, mientras que Gold contiene indicadores agregados.



\### 9.2 Trazabilidad temporal



Los timestamps de eventos, ingesta y decisiones permiten analizar diferentes momentos del ciclo de procesamiento.



\### 9.3 Flexibilidad de estructuras



El uso de JSONB en PostgreSQL permite almacenar metadatos y conjuntos de reglas activadas sin limitarse a estructuras completamente relacionales.



\### 9.4 Formatos analíticos



JSONL permite conservar registros históricos y Parquet proporciona un formato columnar adecuado para procesamiento analítico.



\### 9.5 Evaluación retrospectiva



Las métricas Gold deben interpretarse de acuerdo con la lógica de asociación implementada. No deben presentarse como métricas de clasificación individual ni como resultados de un modelo predictivo.



\## 10. Conclusión



El modelo de datos de BankShield organiza la información financiera sintética mediante una separación clara entre transacciones, decisiones de riesgo, auditoría y analítica.



La combinación de PostgreSQL, JSONL y Parquet permite representar diferentes necesidades de almacenamiento y procesamiento.



El diseño proporciona una base técnica para demostrar competencias de modelado, persistencia, trazabilidad, transformación y construcción de modelos analíticos en una plataforma de ingeniería de datos.



\---



\*\*BANKSHIELD\*\*  

\*Real-Time Banking Fraud Detection \& Risk Analytics\*



\*\*Documento:\*\* Entregable 03 — Modelo de datos y diccionario de datos  

\*\*Versión:\*\* 1.0

