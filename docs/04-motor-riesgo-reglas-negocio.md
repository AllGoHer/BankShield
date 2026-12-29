\# BANKSHIELD



\# Entregable 04 — Motor de riesgo y reglas de negocio



\*\*Proyecto:\*\* BANKSHIELD — Real-Time Banking Fraud Detection \& Risk Analytics



\*\*Versión:\*\* 1.0  

\*\*Tipo de documento:\*\* Diseño funcional del motor de riesgo  

\*\*Componente:\*\* Risk Engine  

\*\*Tecnología:\*\* Python



\---



\## 1. Propósito del documento



Este documento describe el funcionamiento del motor de evaluación de riesgo de BankShield, sus responsabilidades, las reglas de negocio y los resultados que genera.



El Risk Engine constituye uno de los componentes centrales de la plataforma. Recibe señales generadas durante el procesamiento de eventos, evalúa condiciones de riesgo y produce decisiones explicables.



El diseño busca demostrar cómo las reglas de negocio pueden integrarse en una arquitectura de streaming para transformar eventos financieros en información útil para la gestión del riesgo.



\## 2. Objetivo del motor de riesgo



El objetivo del Risk Engine es evaluar señales asociadas con comportamientos transaccionales potencialmente sospechosos.



Sus responsabilidades son:



\- Consumir señales publicadas en Kafka.

\- Interpretar los atributos de cada señal.

\- Evaluar condiciones mediante reglas de negocio.

\- Calcular un score de riesgo.

\- Asignar un nivel de riesgo.

\- Determinar una decisión.

\- Generar una explicación.

\- Publicar el resultado para su persistencia.



El motor trabaja sobre señales agregadas producidas por Flink SQL. No recibe ni utiliza la etiqueta sintética de fraude como entrada para tomar decisiones online.



\## 3. Ubicación dentro de la arquitectura



El Risk Engine forma parte del Hot Path de BankShield.



Flujo funcional:



1\. Transaction Producer genera eventos sintéticos.

2\. Kafka recibe los eventos en `bank.transactions.v1`.

3\. Flink SQL procesa las transacciones y genera señales.

4\. Las señales se publican en `bank.risk-signals.v1`.

5\. Risk Engine consume las señales.

6\. El motor aplica las reglas de evaluación.

7\. Las decisiones se publican en `bank.decisions.v1`.

8\. Decision Writer persiste los resultados en `risk.decisions`.



Esta separación permite mantener independientes el procesamiento de eventos y la evaluación de las reglas de negocio.



\## 4. Principios de evaluación



El motor se basa en los siguientes principios funcionales:



\### 4.1 Evaluación basada en señales



Las reglas se aplican sobre señales generadas por Flink SQL. Estas señales representan patrones agregados y temporales de actividad.



\### 4.2 Scoring explicable



El resultado incorpora un score de riesgo y una explicación que permite identificar las condiciones que motivaron la evaluación.



\### 4.3 Reglas identificables



Cada regla posee un identificador funcional que permite reconocer su propósito y registrar cuándo participa en una decisión.



\### 4.4 Separación entre detección y decisión



Flink identifica patrones y genera señales. El Risk Engine interpreta esas señales y produce decisiones.



\### 4.5 Trazabilidad



Las decisiones incluyen información sobre las reglas activadas, el contexto temporal y los atributos agregados de la señal.



\## 5. Reglas de negocio implementadas



Las siguientes reglas representan las funcionalidades principales documentadas en la implementación actual.



| Código | Nombre | Objetivo funcional |

|---|---|---|

| FR-001 | Velocity Fraud | Identificar actividad transaccional elevada en periodos cortos |

| FR-002 | Card Testing | Detectar patrones compatibles con pruebas de tarjetas |

| FR-003 | Account Takeover | Identificar actividad compatible con apropiación de cuentas |

| FR-004 | Unusual Amount | Detectar operaciones con importes elevados o inusuales |



\### 5.1 FR-001 — Velocity Fraud



\*\*Objetivo:\*\* identificar una concentración elevada de transacciones dentro de una ventana temporal.



\*\*Contexto:\*\* los patrones de alta velocidad pueden indicar automatización, abuso de una cuenta o actividad transaccional anómala.



\*\*Señales de interés:\*\*



\- Cantidad de transacciones.

\- Concentración temporal.

\- Actividad agregada por cliente o cuenta.



\*\*Resultado esperado:\*\* contribuir a la evaluación de riesgo cuando la actividad supera las condiciones definidas por la regla.



\### 5.2 FR-002 — Card Testing



\*\*Objetivo:\*\* identificar patrones compatibles con intentos repetitivos de validación o prueba de tarjetas.



\*\*Contexto:\*\* una sucesión de operaciones y rechazos puede ser indicativa de intentos de comprobar la validez de instrumentos de pago.



\*\*Señales de interés:\*\*



\- Concentración de operaciones.

\- Actividad de rechazo.

\- Comportamiento transaccional dentro de ventanas temporales.



\*\*Resultado esperado:\*\* contribuir a elevar la evaluación de riesgo cuando se identifican patrones compatibles con pruebas de tarjetas.



\### 5.3 FR-003 — Account Takeover



\*\*Objetivo:\*\* identificar actividad compatible con una posible apropiación de cuenta.



\*\*Contexto:\*\* un cambio de comportamiento transaccional puede representar una señal de uso anómalo de una cuenta.



\*\*Señales de interés:\*\*



\- Concentración de actividad.

\- Comportamiento transaccional.

\- Patrones agregados identificados por el procesamiento de streaming.



\*\*Resultado esperado:\*\* contribuir a la evaluación de riesgo ante comportamientos compatibles con actividad anómala de una cuenta.



\### 5.4 FR-004 — Unusual Amount



\*\*Objetivo:\*\* identificar operaciones con importes elevados o inusuales.



\*\*Contexto:\*\* las transacciones de importe significativo pueden requerir una evaluación adicional, especialmente cuando coinciden con otros patrones sospechosos.



\*\*Señales de interés:\*\*



\- Importe agregado.

\- Contexto temporal.

\- Cantidad de operaciones.

\- Combinación con otras señales de riesgo.



\*\*Resultado esperado:\*\* incrementar la evaluación de riesgo cuando se cumplen las condiciones definidas por la regla.



\## 6. Reglas de evolución funcional



Las siguientes reglas representan posibles ampliaciones del motor. No deben considerarse funcionalidades implementadas en la versión actual.



| Código | Regla propuesta | Objetivo |

|---|---|---|

| FR-005 | Geographic Anomaly | Identificar cambios geográficos inusuales |

| FR-006 | Transaction Structuring | Detectar fragmentación sospechosa de operaciones |

| FR-007 | Suspicious Merchant | Identificar actividad anómala asociada a comercios |

| FR-008 | Suspicious Beneficiary | Identificar patrones sospechosos de beneficiarios |

| FR-009 | High-Value Transfer | Evaluar transferencias de importe elevado |

| FR-010 | Suspicious Session Activity | Detectar patrones anómalos asociados a sesiones |



Estas reglas constituyen una línea de evolución funcional y requieren implementación y validación antes de incorporarse al motor.



\## 7. Scoring de riesgo



El Risk Engine utiliza una puntuación de riesgo dentro del rango de 0 a 100.



El score representa una valoración funcional de las señales evaluadas.



| Característica | Descripción |

|---|---|

| Rango | 0 a 100 |

| Valor inferior | Menor riesgo relativo |

| Valor superior | Mayor riesgo relativo |

| Origen | Evaluación de señales y reglas |

| Uso | Determinar el nivel y resultado de riesgo |



El score permite consolidar diferentes condiciones en una evaluación común.



No debe interpretarse como una probabilidad estadística calibrada de fraude.



\## 8. Niveles de riesgo y decisiones



El motor contempla cuatro resultados funcionales:



| Decisión | Interpretación |

|---|---|

| APPROVE | Evaluación compatible con aprobación |

| REVIEW | Requiere revisión adicional |

| CHALLENGE | Requiere una validación adicional |

| BLOCK | Resultado de bloqueo dentro de la simulación |



Los niveles de riesgo asociados se representan mediante categorías como:



\- LOW.

\- MEDIUM.

\- HIGH.

\- CRITICAL.



La asignación concreta depende de la lógica y las condiciones configuradas en el motor.



Estas decisiones son resultados de una simulación técnica y no ejecutan acciones sobre sistemas bancarios reales.



\## 9. Estructura de una decisión



Las decisiones generadas se publican en el topic:



`bank.decisions.v1`



Posteriormente, Decision Writer las persiste en:



`risk.decisions`



La estructura documentada contiene los siguientes campos:



| Campo | Propósito |

|---|---|

| `decision\_id` | Identificar la decisión |

| `signal\_id` | Identificar la señal evaluada |

| `customer\_id` | Identificar al cliente |

| `account\_id` | Identificar la cuenta |

| `channel` | Identificar el canal |

| `risk\_score` | Registrar la puntuación |

| `risk\_level` | Registrar el nivel de riesgo |

| `decision` | Registrar el resultado |

| `triggered\_rules` | Registrar las reglas activadas |

| `explanation` | Explicar la evaluación |

| `window\_start` | Registrar el inicio de la ventana |

| `window\_end` | Registrar el final de la ventana |

| `transaction\_count` | Registrar la cantidad de operaciones |

| `total\_amount` | Registrar el importe agregado |

| `rule\_version` | Identificar la versión de reglas |

| `created\_at` | Registrar la fecha de creación |



Esta estructura facilita el análisis posterior de las decisiones y su relación con las señales originales.



\## 10. Explicabilidad y trazabilidad



La explicabilidad es una característica importante del motor.



Cada decisión conserva información que permite analizar:



\- Qué señal fue evaluada.

\- Qué cliente y cuenta estaban asociados.

\- Qué reglas se activaron.

\- Qué score se asignó.

\- Qué nivel de riesgo se determinó.

\- Qué decisión se generó.

\- Qué ventana temporal fue considerada.



El campo `explanation` proporciona contexto funcional y `triggered\_rules` permite identificar las reglas participantes.



\## 11. Relación con la evaluación retrospectiva



BankShield dispone de un modelo Gold denominado:



`analytics.gold\_fraud\_evaluation`



Este modelo permite analizar retrospectivamente resultados de riesgo y compararlos con las etiquetas sintéticas disponibles en los datos.



La evaluación utiliza asociaciones entre transacciones y decisiones basadas en criterios de cliente, canal y ventana temporal.



Por este motivo:



\- No equivale a una evaluación individual por transacción.

\- No constituye una validación independiente de cada decisión.

\- No representa resultados de Machine Learning.

\- Debe interpretarse como una métrica analítica experimental.



La etiqueta `ground\_truth\_is\_fraud` se utiliza en el análisis retrospectivo y no como entrada del Risk Engine online.



\## 12. Limitaciones y alcance



El motor de riesgo de BankShield tiene un alcance demostrativo.



Sus limitaciones incluyen:



\- Utiliza datos sintéticos.

\- Implementa reglas determinísticas.

\- No incorpora actualmente un modelo de Machine Learning online.

\- No está conectado a sistemas bancarios reales.

\- No ejecuta bloqueos financieros reales.

\- No demuestra una probabilidad calibrada de fraude.

\- No deben atribuirse a las reglas umbrales específicos que no hayan sido verificados en el código.

\- Las reglas FR-005 a FR-010 son propuestas de evolución, no funcionalidades actuales.



\## 13. Evolución futura



Las posibles líneas de evolución incluyen:



1\. Incorporar nuevas reglas de comportamiento.

2\. Evaluar mecanismos de priorización de alertas.

3\. Mejorar la explicación de las decisiones.

4\. Incorporar análisis histórico de comportamiento.

5\. Evaluar modelos de Machine Learning mediante experimentación independiente.

6\. Diseñar mecanismos de retroalimentación y revisión de resultados.



Cualquier evolución deberá validarse mediante pruebas funcionales y evidencia reproducible antes de presentarse como una capacidad implementada.



\## 14. Conclusión



El Risk Engine constituye la capa de evaluación funcional de BankShield.



Su integración con Kafka y Flink SQL permite transformar señales de streaming en decisiones estructuradas, explicables y persistibles.



La separación entre reglas implementadas y reglas futuras mantiene una representación transparente de las capacidades reales del proyecto.



BankShield demuestra así la integración de procesamiento de eventos, evaluación de riesgo basada en reglas, trazabilidad y analítica financiera en una arquitectura local de ingeniería de datos.



\---



\*\*BANKSHIELD\*\*  

\*Real-Time Banking Fraud Detection \& Risk Analytics\*



\*\*Documento:\*\* Entregable 04 — Motor de riesgo y reglas de negocio  

\*\*Versión:\*\* 1.0

