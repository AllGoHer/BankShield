# BANKSHIELD — Documentación técnica

Bienvenido a la documentación técnica de **BankShield**, una plataforma local de ingeniería de datos orientada al procesamiento de transacciones bancarias sintéticas, detección de señales de riesgo y analítica financiera.

La documentación describe la arquitectura, los flujos de datos, las reglas de negocio, los resultados obtenidos y los procedimientos operativos de la plataforma.

## Índice de documentación

| N.º | Documento | Contenido |
|---|---|---|
| 01 | [Arquitectura y funcionamiento](01-arquitectura-y-funcionamiento.md) | Visión general, objetivos y arquitectura de la solución. |
| 02 | [Arquitectura y flujo de datos End-to-End](02-arquitectura-flujo-datos-end-to-end.md) | Hot Path, Cold Path y circulación de eventos. |
| 03 | [Modelo de datos y diccionario](03-modelo-datos-y-diccionario.md) | Esquemas, tablas, campos y granularidad analítica. |
| 04 | [Motor de riesgo y reglas de negocio](04-motor-riesgo-reglas-negocio.md) | Scoring, señales y reglas de evaluación. |
| 05 | [Calidad de datos, trazabilidad y confiabilidad](05-calidad-datos-trazabilidad-confiabilidad.md) | Calidad, metadatos y confiabilidad operacional. |
| 06 | [Resultados, indicadores y evidencias](06-resultados-indicadores-evidencias.md) | Resultados Silver, Gold, evaluación retrospectiva y Grafana. |
| 07 | [Pruebas y validación funcional](07-pruebas-y-validacion-funcional.md) | Estrategia de pruebas, escenarios y evidencias disponibles. |
| 08 | [Despliegue, operación y recuperación](08-despliegue-operacion-recuperacion.md) | Inicio, parada, supervisión y recuperación local. |
| 09 | [Seguridad, configuración y gestión de secretos](09-seguridad-configuracion-secretos.md) | Configuración, credenciales, datos y riesgos de seguridad. |
| 10 | [Roadmap técnico y evolución](10-roadmap-tecnico-evolucion.md) | Prioridades y oportunidades de evolución. |

## Principios de ingeniería

BankShield se desarrolla bajo los siguientes principios:

- Arquitectura orientada a eventos.
- Separación entre procesamiento operacional y analítica histórica.
- Procesamiento de señales de riesgo mediante reglas explicables.
- Trazabilidad de eventos y decisiones.
- Calidad y transformación de datos.
- Observabilidad técnica y de negocio.
- Uso de tecnologías open source.
- Transparencia sobre resultados, garantías y limitaciones.

## Alcance de la solución

BankShield utiliza transacciones sintéticas y se ejecuta localmente. No se conecta a entidades financieras ni ejecuta bloqueos de pagos reales.

La documentación distingue entre:

- Funcionalidades implementadas.
- Resultados obtenidos en ejecuciones concretas.
- Capacidades verificadas.
- Limitaciones técnicas.
- Mejoras propuestas para versiones futuras.

## Información del proyecto

**Proyecto:** BANKSHIELD — Real-Time Banking Fraud Detection & Risk Analytics

**Enfoque:** Data Engineering · Streaming Data Platforms · Financial Risk Analytics

**Stack:** Python · Apache Kafka · Apache Flink SQL · PostgreSQL · Polars · Parquet · Grafana · Docker Compose

**Ejecución:** Local · Open Source · Zero Java

---

*Documentación técnica de BankShield.*