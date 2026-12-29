# BANKSHIELD

# Entregable 01 - Arquitectura y funcionamiento

**Proyecto:** BANKSHIELD - Real-Time Banking Fraud Detection & Risk Analytics

**Versión:** 1.0  
**Tipo de documento:** Arquitectura técnica y descripción n funcional  
**Modalidad:** Proyecto local, open-source y basado en datos sintéticos.

---

## 1. Resumen ejecutivo

BankShield es una plataforma de ingeniería de datos diseñada para procesar transacciones bancarias sintéticas, generar se ales de riesgo, evaluar patrones sospechosos y proporcionar indicadores operacionales y anal ticos.

El proyecto implementa una arquitectura de procesamiento distribuido que combina Apache Kafka, Apache Flink SQL, Python, PostgreSQL, Polars, Parquet y Grafana.

Su objetivo es demostrar cómo una plataforma de datos puede integrar procesamiento de eventos, evaluación de riesgo, almacenamiento analítico y observabilidad en un flujo de trabajo de extremo a extremo.

BankShield funciona  íntegramente en un entorno local mediante Docker Compose.

## 2. Problema de negocio

Las plataformas financieras procesan grandes volúmenes de transacciones que pueden presentar comportamientos anómalos.

Entre los principales desafíos se encuentran:

- Identificar patrones de actividad sospechosa.
- Detectar concentraciones de transacciones en periodos cortos.
- Reconocer operaciones de importe elevado.
- Identificar comportamientos asociados con pruebas de tarjetas.
- Detectar actividad compatible con apropiación de cuentas.
- Mantener trazabilidad de los eventos y decisiones de riesgo.
- Proporcionar indicadores para supervisar la actividad financiera.

BankShield representa una solución técnica experimental para abordar estos desafíos mediante datos sintéticos y reglas explicables.

## 3. Objetivos del proyecto

### 3.1 Objetivo general

Construir una plataforma local de ingeniería de datos para procesar transacciones financieras en tiempo real, generar se ales de riesgo, evaluar decisiones y producir información analítica para la supervisión operacional.

### 3.2 Objetivos específicos

- Ingerir transacciones mediante un productor desarrollado en Python.
- Distribuir eventos utilizando Apache Kafka.
- Procesar eventos mediante Apache Flink SQL.
- Generar se ales de riesgo a partir de patrones temporales.
- Evaluar se ales mediante un motor de reglas en Python.
- Persistir transacciones y decisiones en PostgreSQL.
- Construir una capa histórica Bronze y una capa anal tica Silver.
- Generar modelos Gold mediante consultas SQL.
- Visualizar indicadores operacionales y anal ticos en Grafana.

## 4. Arquitectura tecnológica

| Componente | Tecnología | Responsabilidad |
|---|---|---|
| Ingesta | Python | Generación de transacciones sintéticas |
| Streaming | Apache Kafka | Transporte y distribución de eventos |
| Procesamiento | Apache Flink SQL | Detección de patrones y generación de señales |
| Evaluación de riesgo | Python | Scoring y aplicación de reglas |
| Almacenamiento operacional | PostgreSQL | Persistencia de transacciones y decisiones |
| Data Lake local | JSONL y Parquet | Almacenamiento histórico y analítico |
| Transformación | Polars | Procesamiento batch de datos |
| Capa Gold | SQL | Construcción de indicadores agregados |
| Observabilidad | Grafana | Visualización de métricas y resultados |
| Orquestación local | Docker Compose | Ejecución de servicios |

## 5. Arquitectura lógica

BankShield está  organizado en dos flujos complementarios.

### 5.1 Hot Path - Procesamiento en tiempo real

El Hot Path procesa las transacciones y genera decisiones de riesgo.

Flujo:

1. El Transaction Producer genera eventos financieros sintéticos.
2. Los eventos se publican en `bank.transactions.v1`.
3. Flink SQL procesa los eventos utilizando Event Time, Watermarks y ventanas temporales.
4. Flink genera señales de riesgo y las publica en `bank.risk-signals.v1`.
5. El Risk Engine evalúa las señales y aplica reglas de negocio.
6. Las decisiones se publican en `bank.decisions.v1`.
7. Los consumidores independientes persisten transacciones y decisiones en PostgreSQL.
8. Grafana consulta los datos almacenados para presentar indicadores.

### 5.2 Cold Path - Procesamiento histórico y analítico

El Cold Path conserva y transforma los eventos para facilitar su análisis posterior.

Flujo:

1. Bronze Writer consume los eventos de `bank.transactions.v1`.
2. Los eventos se almacenan en archivos JSONL.
3. Los archivos Bronze conservan metadatos de Kafka y de ingesta.
4. Polars transforma los registros Bronze en un archivo Parquet Silver.
5. PostgreSQL proporciona los datos operacionales utilizados para construir los modelos Gold.
6. Las consultas SQL generan métricas agregadas.
7. Grafana presenta indicadores operacionales y analíticos.

**Importante:** La capa Gold se construye a partir de las tablas operacionales de PostgreSQL. No es una transformación directa de Silver.

## 6. Flujo de eventos Kafka

La plataforma utiliza los siguientes topics:

| Topic | Función |
|---|---|
| `bank.transactions.v1` | Transacciones financieras |
| `bank.risk-signals.v1` | Señales generadas por Flink |
| `bank.decisions.v1` | Decisiones del motor de riesgo |
| `bank.dlq.v1` | Topic destinado a mensajes que requieren tratamiento de errores |

La arquitectura desacopla la producción, el procesamiento, la evaluación y la persistencia mediante la mensajería distribuida.

La existencia del topic DLQ no implica que todos los errores están automáticamente encaminados a él.

## 7. Procesamiento de se ales de riesgo

Flink SQL analiza los eventos mediante características temporales y agregaciones.

Entre las se ales contempladas se encuentran:

- Velocidad de transacciones.
- Importes elevados.
- Concentración de operaciones rechazadas.
- Actividad compatible con apropiación de cuentas.

La configuración observada incluye:

- Event Time.
- Watermark de 5 segundos.
- Ventanas TUMBLE de 10 segundos.

El resultado del procesamiento se publica para su evaluación posterior por el Risk Engine.

## 8. Motor de riesgo

El Risk Engine está  desarrollado en Python.

Su responsabilidad es evaluar las señales generadas por el procesamiento de streaming y producir decisiones explicables.

Las reglas funcionales principales son:

| Código | Regla | Descripción |
|---|---|---|
| FR-001 | Velocity Fraud | Actividad transaccional elevada en periodos cortos |
| FR-002 | Card Testing | Patrones compatibles con pruebas de tarjetas |
| FR-003 | Account Takeover | Actividad compatible con apropiación de cuentas |
| FR-004 | Unusual Amount | Operaciones con importes inusuales |

El motor utiliza un score de riesgo de 0 a 100 y contempla los siguientes resultados:

- APPROVE
- REVIEW
- CHALLENGE
- BLOCK

Las decisiones incluyen información explicativa y las reglas que se activaron.

Estas reglas constituyen una lógica experimental de evaluación de riesgo, no un sistema bancario de autorización conectado a entidades financieras reales.

## 9. Modelo de almacenamiento

PostgreSQL organiza la información en los siguientes esquemas:

| Esquema | Responsabilidad |
|---|---|
| `core` | Transacciones financieras |
| `risk` | Decisiones de riesgo |
| `analytics` | Indicadores y modelos analíticos |
| `audit` | Información de auditor a y offsets |

Tablas principales:

- `core.transactions`
- `risk.decisions`
- `audit.kafka_offsets`
- `analytics.gold_transaction_metrics`
- `analytics.gold_risk_metrics`
- `analytics.gold_fraud_evaluation`

La separación por esquemas permite distinguir los datos operacionales, las decisiones y los resultados analíticos.

## 10. Arquitectura de datos: Bronze, Silver y Gold

### Bronze

Almacena eventos históricos en archivos JSONL.

Conserva el payload original junto con metadatos de trazabilidad, como topic, partition, offset, timestamp de Kafka y fecha de ingesta.

### Silver

Representa los datos transformados y estructurados mediante Polars.

El resultado se almacena en formato Parquet para facilitar el procesamiento analítico.

### Gold

Contiene modelos agregados construidos mediante SQL sobre PostgreSQL.

Los modelos implementados son:

- `gold_transaction_metrics`
- `gold_risk_metrics`
- `gold_fraud_evaluation`

Su finalidad es proporcionar indicadores consolidados para el análisis financiero y la supervisión del riesgo.

## 11. Observabilidad y visualización

Grafana proporciona una vista consolidada de la operación de BankShield.

El dashboard implementado es:

**BankShield | Risk Operations Overview**

Incluye nueve paneles:

1. Total Risk Decisions.
2. High / Critical Decisions.
3. Average Risk Score.
4. Total Observed Amount.
5. Risk Decisions Over Time.
6. Decisions by Channel.
7. Gold | Transactions by Channel.
8. Gold | Fraud Detection Effectiveness.
9. Gold | Fraud Evaluation Outcomes.

El dashboard combina indicadores operacionales y métricas analíticas de la capa Gold.

## 12. Resultados técnicos observados

Durante la ejecución documentada del proyecto se obtuvieron los siguientes resultados:

### Silver

- Registros procesados: 8,550.
- Registros válidos: 8,550.
- Registros inválidos: 0.
- Columnas: 25.
- Formato de almacenamiento: Parquet.

### Gold

En el snapshot analático registrado:

- Transacciones agregadas: 10,426.
- Importe observado: S/ 11,521,672.11.
- Canales analizados: CARD, DIGITAL y TRANSFER.

Estos resultados corresponden a ejecuciones y snapshots concretos del entorno de desarrollo. No representan métricas de producción ni garantías de rendimiento.

## 13. Limitaciones y alcance

BankShield es un proyecto demostrativo de ingeniería de datos.

Sus principales limitaciones son:

- Utiliza datos sintéticos.
- Opera en un entorno local.
- No está  conectado a sistemas bancarios reales.
- No ejecuta bloqueos reales de transacciones.
- No incorpora actualmente un modelo de Machine Learning en el flujo online.
- La evaluación Gold es retrospectiva y no equivale a una clasificación independiente por transacción.
- No se ha demostrado una garantía Exactly-Once de extremo a extremo.
- No se presentan métricas de latencia o throughput como resultados de producción.

Estas limitaciones delimitan el alcance real de la implementación y evitan atribuirle capacidades que todavía no han sido desarrolladas o verificadas.

## 14. Conclusión

BankShield demuestra la integración de tecnologías de ingeniería de datos para construir una plataforma de procesamiento de eventos financieros, evaluación de riesgo, almacenamiento histórico y observabilidad analítica.

El proyecto reúne conocimientos de:

- Data Engineering.
- Real-Time Stream Processing.
- Apache Kafka.
- Apache Flink SQL.
- Python.
- PostgreSQL.
- Polars.
- Parquet.
- Data Modeling.
- Data Quality.
- Risk Analytics.
- Grafana.

Su arquitectura permite demostrar un flujo de datos de extremo a extremo, desde la generación de eventos hasta la presentación de indicadores de negocio, manteniendo una separación clara entre procesamiento operacional y analítica histórica.

---

**BANKSHIELD**  
*Real-Time Banking Fraud Detection & Risk Analytics*

**Documento:** Entregable 01 - Arquitectura y funcionamiento  
**Versión:** 1.0