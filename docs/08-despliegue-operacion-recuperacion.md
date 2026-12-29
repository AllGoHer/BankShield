# BANKSHIELD — Entregable 08

# Despliegue, operación y recuperación



## 1. Propósito



Este documento describe el procedimiento operativo de BankShield en su entorno local.



Se documentan los componentes de infraestructura, los mecanismos de inicio y parada, las verificaciones de estado y las consideraciones de recuperación.



El objetivo es que el proyecto pueda comprenderse y operarse de manera reproducible desde un entorno Windows 11 con Docker Desktop, PowerShell y Docker Compose.



## 2. Entorno de ejecución



BankShield se ejecuta localmente y utiliza contenedores Docker para desplegar los servicios principales.



| Elemento | Tecnología |

|---|---|

| Sistema operativo | Windows 11 |

| Terminal | PowerShell |

| Contenedores | Docker Desktop |

| Orquestación local | Docker Compose |

| Streaming | Apache Kafka 3.9.0 |

| Procesamiento | Apache Flink SQL |

| Base de datos | PostgreSQL 17.11 |

| Transformación | Polars |

| Observabilidad | Grafana 13.2.4 |

| Lenguaje de desarrollo | Python |

| Automatización | PowerShell |



La arquitectura no requiere una suscripción a servicios cloud para ejecutar la demostración local.



## 3. Componentes desplegados



Los servicios principales se organizan de la siguiente manera:



| Servicio | Responsabilidad |

|---|---|

| Kafka | Distribución de eventos. |

| PostgreSQL | Persistencia operacional y analítica. |

| Flink JobManager | Coordinación de trabajos Flink. |

| Flink TaskManager | Ejecución de tareas de procesamiento. |

| Grafana | Visualización y observabilidad. |

| Transaction Producer | Generación de transacciones sintéticas. |

| Risk Engine | Evaluación de señales y decisiones. |

| Transaction Writer | Persistencia de transacciones. |

| Decision Writer | Persistencia de decisiones. |

| Bronze Writer | Captura de eventos en archivos JSONL. |



Los componentes Python complementan los servicios desplegados mediante Docker Compose.



## 4. Interfaces locales



Las interfaces y puertos principales son:



| Componente | Dirección local |

|---|---|

| Grafana | http://localhost:3000 |

| Flink Dashboard | http://localhost:8081 |

| Kafka | localhost:9092 |

| PostgreSQL | localhost:5433 |



Estas direcciones corresponden al entorno local configurado para el proyecto.



## 5. Estructura operativa



Los scripts de operación se encuentran en el directorio:



`scripts/`



| Archivo | Función |

|---|---|

| `start_bankshield.ps1` | Inicio del entorno BankShield. |

| `stop_bankshield.ps1` | Parada del entorno. |

| `healthcheck.ps1` | Revisión del estado de los componentes. |

| `run_silver.ps1` | Ejecución de la transformación Bronze-to-Silver. |



Los scripts centralizan las operaciones habituales y reducen la necesidad de ejecutar manualmente cada componente.



## 6. Inicio del entorno



Desde el directorio raíz del proyecto, el procedimiento de inicio utiliza:



```powershell

.\scripts\start_bankshield.ps1

```



Este script constituye el punto de entrada operativo para iniciar BankShield.



Después del inicio, se recomienda comprobar el estado de los servicios y consultar las interfaces locales.



La disponibilidad de cada componente debe confirmarse mediante las verificaciones correspondientes.



## 7. Verificación del estado



Para consultar el estado del entorno se dispone de:



```powershell

.\scripts\healthcheck.ps1

```



También puede consultarse el estado de los contenedores mediante:



```powershell

docker compose ps

```



Estas comprobaciones permiten identificar servicios activos y detectar componentes que no se encuentran disponibles.



Un contenedor en estado activo no demuestra por sí solo que toda la cadena de procesamiento esté funcionando correctamente.



## 8. Operación y seguimiento



Una vez iniciado el entorno, la operación puede supervisarse desde las interfaces disponibles:



### Grafana



`http://localhost:3000`



Permite consultar indicadores operacionales y analíticos del dashboard BankShield.



### Flink



`http://localhost:8081`



Permite observar los trabajos de procesamiento y el estado de los componentes de Flink.



### Kafka



La distribución de eventos se realiza mediante los topics definidos:



- `bank.transactions.v1`

- `bank.risk-signals.v1`

- `bank.decisions.v1`

- `bank.dlq.v1`



### PostgreSQL



La base de datos permite consultar las transacciones, decisiones y modelos analíticos.



## 9. Ejecución de Silver



La transformación de datos se ejecuta mediante:



```powershell

.\scripts\run_silver.ps1

```



El procedimiento Bronze-to-Silver utiliza Polars para procesar los archivos JSONL y generar el resultado Parquet.



La ejecución documentada produjo 8,550 registros válidos y un archivo de 486,122 bytes.



El resultado corresponde al snapshot de aquella ejecución y no debe interpretarse como un volumen fijo para ejecuciones posteriores.



## 10. Parada del entorno



Para detener el entorno se utiliza:



```powershell

.\scripts\stop_bankshield.ps1

```



Este procedimiento permite gestionar la parada mediante el script operativo del proyecto.



La parada debe realizarse considerando los procesos Python y los servicios Docker que se encuentren activos.



## 11. Recuperación operacional



BankShield dispone de scripts que facilitan el inicio y la revisión de sus componentes.



Ante una interrupción, el procedimiento general consiste en:



1\. Consultar el estado de los contenedores.

2\. Identificar los servicios que no están activos.

3\. Revisar los registros de los componentes afectados.

4\. Utilizar el procedimiento de inicio previsto para el entorno.

5\. Ejecutar el healthcheck.

6\. Comprobar las interfaces y la disponibilidad de los componentes.



La recuperación debe validarse mediante evidencias de funcionamiento y no solamente por el estado de los contenedores.



No se afirma que el procedimiento garantice recuperación automática integral ni continuidad sin pérdida de eventos.



## 12. Persistencia y conservación de datos



BankShield utiliza PostgreSQL para almacenar información operacional y analítica.



La capa Bronze conserva eventos en archivos JSONL y la capa Silver genera archivos Parquet.



La conservación de datos depende de la configuración de volúmenes, directorios y mecanismos de persistencia del entorno local.



Para proteger la información del proyecto se recomienda conservar:



- Configuración de Docker Compose.

- Archivos de configuración y variables de entorno de ejemplo.

- Código fuente.

- Scripts operativos.

- Archivos Bronze y Silver que se deseen mantener como evidencias.

- Documentación y consultas SQL.

- Configuración del dashboard Grafana.



El archivo `.env` contiene configuración local y no debe publicarse con credenciales o secretos.




### 12.1. Identificación y persistencia idempotente de transacciones

Durante la operación se incorporaron controles para evitar colisiones de
identificadores cuando el productor se reinicia.

**Identificación de eventos**

- El productor genera `transaction_id` mediante UUID.
- Los nuevos identificadores no dependen de un contador secuencial reiniciado.
- Los registros históricos conservan sus identificadores originales.

**Persistencia en PostgreSQL**

El Transaction Writer utiliza `ON CONFLICT DO NOTHING` para tolerar conflictos
con las restricciones únicas de `event_id` y `transaction_id`.

La operación permite ignorar registros que entren en conflicto con dichas
restricciones, evitando insertar otra fila con el mismo identificador.

**Confirmación de offsets Kafka**

El procedimiento implementado es:

1. El consumidor obtiene un mensaje de `bank.transactions.v1`.
2. Ejecuta la inserción en PostgreSQL.
3. Completa la transacción de base de datos.
4. Confirma individualmente el offset correspondiente a la partición y mensaje.
5. Registra si la transacción fue insertada o ignorada por conflicto.

Ante un error de procesamiento, el consumidor se cierra y entra en el ciclo de
reconexión. Al no confirmar el offset pendiente, Kafka puede entregar nuevamente
el mensaje desde la última posición confirmada.

Este mecanismo reduce el riesgo de omitir mensajes por confirmaciones
indebidamente adelantadas. La idempotencia protege la persistencia frente a
reentregas, pero no constituye una garantía Exactly-Once end-to-end.

### 12.2. Reconstrucción aislada del Transaction Writer

Cuando se modifica el código del escritor, puede actualizarse únicamente ese
servicio desde la raíz del proyecto:

```powershell
docker compose build transaction-writer
docker compose up -d --no-deps transaction-writer
docker compose ps transaction-writer
```

Para revisar su ejecución:

```powershell
docker logs --since 5m bankshield-transaction-writer
```

Para consultar el avance del grupo consumidor:

```powershell
docker exec bankshield-kafka /opt/kafka/bin/kafka-consumer-groups.sh `
    --bootstrap-server localhost:9092 `
    --describe `
    --group bankshield-postgres-transactions-v1
```

La reconstrucción aislada evita solicitar la recreación de los demás servicios
mediante este procedimiento. La disponibilidad efectiva debe comprobarse
después de la operación.

## 13. Seguridad operativa



Las siguientes prácticas forman parte de las recomendaciones de operación:



- No publicar credenciales reales.

- Mantener `.env` fuera del repositorio.

- Utilizar `.env.example` sin secretos.

- Evitar exponer puertos locales a redes externas innecesariamente.

- No incluir datos personales reales en los escenarios sintéticos.

- Mantener control sobre los archivos de configuración.

- Revisar los permisos de acceso a los servicios.



BankShield es una plataforma demostrativa y no ha sido certificada como sistema financiero productivo.



## 14. Limitaciones operacionales



El entorno actual tiene las siguientes limitaciones:



- Ejecución local dependiente de los recursos del equipo.

- Sin infraestructura de alta disponibilidad.

- Sin SLA de producción.

- Sin recuperación integral certificada.

- Sin garantía Exactly-Once end-to-end demostrada.

- Sin pruebas de carga bancaria a gran escala.

- Sin despliegue cloud obligatorio.

- Sin certificación de seguridad para producción.



Estas limitaciones delimitan el alcance de la solución y evitan atribuirle capacidades que no han sido verificadas.



## 15. Evolución operativa



Las siguientes mejoras pueden considerarse para versiones posteriores:



- Automatizar pruebas de recuperación.

- Incorporar validaciones de integridad después de reinicios.

- Medir tiempos de inicio y recuperación.

- Implementar procedimientos documentados de respaldo y restauración.

- Ampliar el monitoreo de infraestructura.

- Incorporar pruebas de carga controladas.

- Formalizar procedimientos de gestión de incidentes.



Estas mejoras representan oportunidades futuras, no funcionalidades que deban darse por implementadas.



## 16. Conclusión



BankShield dispone de una estructura operativa local basada en Docker Compose, PowerShell y servicios especializados para streaming, procesamiento, persistencia y observabilidad.



La incorporación de scripts de inicio, parada, healthcheck y transformación Silver facilita la operación y demostración del proyecto.



La documentación de los procedimientos y sus limitaciones permite presentar una arquitectura reproducible, con responsabilidades operativas identificables y una base clara para futuras mejoras.



**BANKSHIELD — Real-Time Banking Fraud Detection & Risk Analytics**



*An Open-Source, Zero-Java Streaming Platform for Financial Transaction Intelligence.*

