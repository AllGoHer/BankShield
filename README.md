# BANKSHIELD — Real-Time Banking Fraud Detection & Risk Analytics

![image](https://github.com/user-attachments/assets/1b9441f4-ef15-4bad-b5dc-e9317280bb0b)
**Plataforma local de ingeniería de datos para detección de fraude bancario, evaluación de riesgo transaccional y analítica en tiempo real.**

<p align="center">
  <strong>Python · Apache Kafka · Apache Flink SQL · PostgreSQL · Polars · Docker · Grafana</strong>
</p>

---

## 1. Visión del proyecto

BankShield es una plataforma de ingeniería de datos diseñada para simular el procesamiento y análisis de transacciones bancarias en tiempo real.

El proyecto integra una arquitectura de eventos que permite generar transacciones sintéticas, evaluar señales de riesgo, procesar información mediante streaming, conservar eventos y construir indicadores analíticos.

Su propósito es demostrar cómo diferentes tecnologías de Data Engineering pueden integrarse para desarrollar una solución de análisis de riesgo transaccional.

BankShield se desarrolla en un entorno local y utiliza datos sintéticos. No establece conexiones con entidades bancarias, no procesa operaciones financieras reales y no ejecuta bloqueos reales de transacciones.

## 2. Problema de negocio

Las plataformas financieras necesitan analizar grandes volúmenes de operaciones y detectar comportamientos potencialmente sospechosos con suficiente rapidez para facilitar decisiones de riesgo.

Entre los desafíos se encuentran:

- Procesamiento continuo de eventos transaccionales.
- Identificación de patrones de comportamiento sospechosos.
- Evaluación de reglas de negocio por canal.
- Trazabilidad de transacciones y decisiones.
- Conservación de información histórica.
- Construcción de indicadores para análisis y supervisión.

BankShield reproduce estos desafíos mediante una arquitectura distribuida de procesamiento de eventos y analítica de datos.

## 3. Objetivos técnicos

1. Implementar una arquitectura orientada a eventos.
2. Desacoplar la generación de transacciones y su procesamiento.
3. Evaluar señales de riesgo mediante reglas de negocio.
4. Procesar eventos utilizando Apache Flink SQL.
5. Implementar persistencia transaccional y analítica con PostgreSQL.
6. Construir capas de datos Bronze, Silver y Gold.
7. Incorporar controles de calidad y trazabilidad.
8. Proporcionar observabilidad mediante Grafana.
9. Automatizar operaciones locales de inicio, validación y recuperación.

## 4. Arquitectura de la solución

BankShield combina dos flujos complementarios:

### 4.1. Hot Path — Procesamiento en tiempo real

Responsable del procesamiento continuo de eventos y evaluación del riesgo.

Flujo conceptual:

1. Transaction Producer genera transacciones sintéticas.
2. Apache Kafka recibe y distribuye los eventos.
3. Risk Engine evalúa las señales y reglas de negocio.
4. Apache Flink SQL procesa los flujos correspondientes.
5. Los consumidores persisten los eventos y resultados.
6. PostgreSQL proporciona estructuras para consulta y análisis.

### 4.2. Cold Path — Persistencia y analítica

Responsable de conservar, transformar y explotar información histórica.

Flujo conceptual:

1. Bronze conserva eventos originales en formato JSONL.
2. Silver transforma y normaliza información mediante Polars.
3. Los datos Silver se almacenan en formato Parquet.
4. Gold consolida estructuras e indicadores analíticos mediante SQL.
5. Grafana proporciona visualización de indicadores y supervisión.

### 4.3. Diagrama conceptual

```mermaid
flowchart TB
    A[Transaction Producer] --> B[Apache Kafka KRaft]

    B --> C[Risk Engine]
    B --> D[Apache Flink SQL]

    C --> E[Risk Signals]
    E --> B

    B --> F[Bronze Writer]
    B --> G[Transaction Writer]
    B --> H[Decision Writer]

    F --> I[Bronze JSONL]
    G --> J[PostgreSQL]
    H --> J

    I --> K[Silver Transformation]
    K --> L[Polars / Parquet]

    L --> M[Gold SQL]
    J --> M

    M --> N[Gold Analytics]
    J --> O[Grafana]
    N --> O
```

*Diagrama conceptual de los flujos funcionales de BankShield.*

### 4.4. Confiabilidad de eventos y persistencia

BankShield incorpora controles de idempotencia y confirmación de offsets para
reducir el riesgo de pérdida o duplicación de transacciones durante la ingesta.

**Identificación de transacciones**
- El productor genera identificadores UUID para cada nueva transacción.
- Esto evita reutilizar identificadores secuenciales cuando el productor se reinicia.
- Los identificadores históricos se conservan sin modificaciones.

**Persistencia idempotente**
- PostgreSQL aplica restricciones de unicidad sobre `event_id` y `transaction_id`.
- Transaction Writer utiliza `ON CONFLICT DO NOTHING` para ignorar registros que
  entren en conflicto con dichas restricciones.
- La persistencia evita insertar nuevamente una transacción ya registrada.

**Confirmación de offsets**
- La escritura en PostgreSQL se completa antes de confirmar el mensaje en Kafka.
- El consumidor confirma individualmente el offset de la partición procesada.
- Ante un error, el consumidor se cierra y reconecta sin confirmar el mensaje
  pendiente, permitiendo su reprocesamiento.

Estos controles proporcionan persistencia idempotente en el consumidor de
transacciones. No representan una garantía Exactly-Once de extremo a extremo
para todos los componentes de la arquitectura.

## 5. Tecnologías utilizadas

| Tecnología | Responsabilidad |
|---|---|
| Python | Desarrollo de productores, consumidores y lógica de riesgo |
| Apache Kafka | Mensajería distribuida y transporte de eventos |
| Kafka KRaft | Gestión de metadatos del clúster Kafka |
| Apache Flink SQL | Procesamiento de flujos |
| PostgreSQL | Persistencia y consultas analíticas |
| Polars | Transformación y procesamiento de datos |
| Parquet | Almacenamiento columnar |
| JSONL | Conservación de eventos originales |
| Docker Compose | Orquestación del entorno local |
| Grafana | Visualización y observabilidad |
| PowerShell | Automatización y operación en Windows |

## 6. Arquitectura de eventos

BankShield utiliza los siguientes tópicos:

| Tópico | Propósito |
|---|---|
| `bank.transactions.v1` | Eventos transaccionales |
| `bank.risk-signals.v1` | Señales generadas por el análisis de riesgo |
| `bank.decisions.v1` | Decisiones de evaluación |
| `bank.dlq.v1` | Tópico provisionado para una estrategia DLQ; el enrutamiento automático no está verificado en esta versión |

La separación de tópicos permite desacoplar responsabilidades y organizar el intercambio de información entre componentes.

## 7. Motor de riesgo

El Risk Engine implementa reglas de negocio identificadas como FR-001 a FR-004.

Estas reglas permiten evaluar condiciones y señales relacionadas con el comportamiento transaccional.

El motor contempla las siguientes categorías de decisión:

| Decisión | Interpretación |
|---|---|
| APPROVE | Aprobar según las reglas evaluadas |
| REVIEW | Enviar a revisión |
| CHALLENGE | Solicitar validación adicional |
| BLOCK | Clasificar para bloqueo simulado |

Las decisiones representan resultados de la simulación y no ejecutan acciones sobre sistemas bancarios reales.

## 8. Modelo de datos: Bronze, Silver y Gold

### Bronze — Raw Data

Conservación de eventos originales.

Características:
- Formato JSONL.
- Persistencia de información de origen.
- Base para auditoría y reprocesamiento.

### Silver — Cleaned and Conformed Data

Preparación y normalización mediante Polars.

Características:
- Transformación de datos.
- Identificación de problemas de calidad.
- Almacenamiento en Parquet.
- Preparación para análisis posteriores.

### Gold — Business Analytics

Consolidación de información mediante SQL.

Características:
- Indicadores analíticos.
- Agregaciones de negocio.
- Información preparada para visualización.

## 9. Resultados y evidencias

Los siguientes resultados corresponden a ejecuciones y evaluaciones realizadas durante el desarrollo local.

### 9.1. Auditoría de Silver

| Indicador | Resultado observado |
|---|---:|
| Archivos Bronze procesados | 20,461 |
| Registros Silver | 400,278 |
| Columnas | 13 |
| Registros con burst = true | 720 |
| Valores nulos en timestamps | 4,432 |
| Filas afectadas por timestamps nulos | 4,454 |
| Call IDs duplicados | 22 |

Estos valores corresponden a una ejecución de auditoría específica y no representan una capacidad permanente de procesamiento.

### 9.2. Evaluación retrospectiva por canal

| Canal | Recall observado |
|---|---:|
| CARD | 56.50% |
| DIGITAL | 100.00% |
| TRANSFER | 22.06% |

Los resultados corresponden a una evaluación retrospectiva de reglas de riesgo sobre el conjunto de datos utilizado.

No representan métricas de un modelo predictivo de Machine Learning ni garantizan resultados futuros.

### 9.3. Observabilidad

BankShield incorpora un dashboard de Grafana con nueve paneles para supervisión operacional y analítica.

La visualización complementa los procesos de persistencia y consulta de información.

![Dashboard de Grafana de BankShield](docs/images/bankshield-grafana-dashboard.png)

*Dashboard de observabilidad de BankShield: nueve paneles de supervisión operacional y analítica.*

## 10. Estructura del proyecto

```text
BankShield/
│
├── producer/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── consumers/
│   ├── bronze_writer.py
│   ├── decision_writer.py
│   ├── transaction_writer.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── risk_engine/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── flink/
│   ├── Dockerfile
│   └── README.md
│
├── transformations/
│   ├── refresh_gold.sql
│   └── silver_from_bronze.py
│
├── postgres/
│
├── grafana/
│
├── tests/
│   └── test_risk_engine.py
│
├── scripts/
│   ├── healthcheck.ps1
│   ├── run_silver.ps1
│   ├── start_bankshield.ps1
│   └── stop_bankshield.ps1
│
├── docs/
│   ├── 01-arquitectura-y-funcionamiento.md
│   ├── 02-arquitectura-flujo-datos-end-to-end.md
│   ├── 03-modelo-datos-y-diccionario.md
│   ├── 04-motor-riesgo-reglas-negocio.md
│   ├── 05-calidad-datos-trazabilidad-confiabilidad.md
│   ├── 06-resultados-indicadores-evidencias.md
│   ├── 07-pruebas-y-validacion-funcional.md
│   ├── 08-despliegue-operacion-recuperacion.md
│   ├── 09-seguridad-configuracion-secretos.md
│   ├── 10-roadmap-tecnico-evolucion.md
│   └── README.md
│
├── data/
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 11. Ejecución local

### Requisitos

- Windows 11.
- Docker Desktop con Docker Compose.
- PowerShell.
- Python 3.12 para las transformaciones Silver.
- Git para gestión del código fuente.

### 11.1. Configuración inicial

Crear el archivo de configuración local a partir de la plantilla:

```powershell
Copy-Item .env.example .env
```

Configurar las variables necesarias, especialmente `POSTGRES_PASSWORD`.

El archivo `.env` contiene configuración local y no debe publicarse en GitHub.

### 11.2. Inicio de BankShield

```powershell
.\scripts\start_bankshield.ps1
```

El script:

1. Comprueba la existencia de `.env`.
2. Valida la configuración mediante `docker compose config --quiet`.
3. Construye las imágenes necesarias.
4. Solicita el inicio de los servicios en segundo plano.

### 11.3. Verificación operacional

```powershell
.\scripts\healthcheck.ps1
```

Comprueba:

- Estado de los contenedores mediante Docker Compose.
- Endpoint de Flink: `http://localhost:8081/overview`.
- Endpoint de salud de Grafana: `http://localhost:3000/api/health`.

Esta verificación es operacional y no sustituye pruebas funcionales de extremo a extremo.

### 11.4. Ejecución de Silver

```powershell
.\scripts\run_silver.ps1
```

El script:

1. Crea un entorno virtual con Python 3.12 si no existe.
2. Actualiza pip.
3. Instala las dependencias de `requirements.txt`.
4. Ejecuta `transformations/silver_from_bronze.py`.

### 11.5. Detención de servicios

```powershell
.\scripts\stop_bankshield.ps1
```

Detiene los servicios mediante Docker Compose y conserva los volúmenes persistentes.

La detención no implica eliminar los datos almacenados.

## 12. Seguridad y protección de datos

El proyecto contempla prácticas básicas de protección de configuración:

- Variables de entorno para configuración sensible.
- Exclusión de `.env` mediante `.gitignore`.
- Exclusión de entornos virtuales.
- Exclusión de archivos generados y temporales.
- Separación entre configuración de ejemplo y configuración local.

Los datos utilizados son sintéticos y no deben introducirse credenciales reales ni información bancaria personal.

## 13. Limitaciones técnicas

BankShield es un proyecto de portafolio desarrollado en un entorno local.

Sus principales limitaciones son:

- Utiliza transacciones sintéticas.
- No está conectado a infraestructura bancaria real.
- No ejecuta bloqueos financieros reales.
- No se han establecido garantías de latencia productiva.
- No se declara rendimiento de producción ni escalabilidad certificada.
- No se afirma procesamiento Exactly-Once extremo a extremo.
- Los resultados retrospectivos dependen de los datos y reglas evaluados.
- Los resultados de calidad de datos corresponden a ejecuciones específicas.

## 14. Roadmap técnico

Las siguientes iniciativas representan oportunidades de evolución:

- Ampliación de las reglas de detección de fraude.
- Mejora de la calidad y validación de datos.
- Evaluación de métricas adicionales de detección.
- Incorporación de Machine Learning.
- Pruebas de carga y medición de latencia.
- Fortalecimiento de la observabilidad.
- Ampliación de las capacidades de auditoría.
- Evaluación de estrategias de recuperación y resiliencia.

## 15. Documentación técnica

La documentación detallada se encuentra en [`docs/`](docs/README.md).

Incluye arquitectura, flujo de datos, modelo de información, reglas de riesgo, calidad, resultados, pruebas, operación, seguridad y roadmap.

---

## Autor

**Allan Gonzales**

**BankShield — Real-Time Banking Fraud Detection & Risk Analytics**

Proyecto de portafolio orientado a demostrar capacidades de ingeniería de datos, procesamiento de eventos, streaming analytics y análisis de riesgo transaccional.
