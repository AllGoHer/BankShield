\# BANKSHIELD — Entregable 09

\# Seguridad, configuración y gestión de secretos



\## 1. Propósito



Este documento describe los criterios de seguridad aplicables a BankShield, con especial atención a la configuración del entorno local, protección de credenciales, tratamiento de datos y exposición de servicios.



El objetivo es establecer prácticas que reduzcan riesgos durante el desarrollo, ejecución y publicación del proyecto.



BankShield es una plataforma demostrativa con datos sintéticos. No procesa información bancaria real ni está certificada para operar en producción financiera.



\## 2. Alcance de seguridad



La seguridad se aborda desde cinco perspectivas:



\- Gestión de configuración.

\- Protección de credenciales y secretos.

\- Seguridad de los datos.

\- Exposición de servicios y puertos.

\- Publicación y mantenimiento del repositorio.



La documentación diferencia las prácticas recomendadas de los controles cuya implementación no ha sido verificada.



\## 3. Gestión de configuración



BankShield utiliza archivos de configuración para facilitar la ejecución local.



Los archivos principales son:



\- `.env`: variables de configuración del entorno local.

\- `.env.example`: plantilla de configuración sin secretos reales.

\- `docker-compose.yml`: definición de los servicios y su configuración.

\- Archivos de configuración específicos de los componentes.



El archivo `.env` debe permanecer fuera del repositorio público.



El archivo `.env.example` debe contener únicamente nombres de variables y valores de ejemplo que no permitan acceder a servicios o cuentas reales.



\## 4. Protección de credenciales



Las credenciales utilizadas durante la ejecución local deben tratarse como información confidencial.



Se establecen las siguientes recomendaciones:



1\. No publicar contraseñas en archivos Markdown.

2\. No incluir credenciales reales en capturas de pantalla.

3\. No almacenar secretos directamente en el código fuente.

4\. Evitar introducir contraseñas en comandos que puedan quedar registrados innecesariamente.

5\. No compartir archivos `.env` con terceros.

6\. Rotar cualquier credencial que haya sido expuesta accidentalmente.



La protección depende de la configuración efectiva de cada servicio y del manejo responsable de los archivos locales.



La existencia de `.env.example` no constituye por sí sola una solución de gestión centralizada de secretos.



\## 5. Seguridad de PostgreSQL



PostgreSQL almacena las transacciones, decisiones y modelos analíticos de BankShield.



La base de datos debe utilizar credenciales configuradas localmente y limitar su exposición a los servicios que necesitan acceder a ella.



Es importante considerar:



\- Protección de las credenciales de conexión.

\- Restricción de los puertos publicados.

\- Separación entre datos operacionales y analíticos mediante esquemas.

\- Evitar la publicación de información sensible.

\- Uso exclusivo de información sintética en las demostraciones.



Los esquemas utilizados son:



\- `core`

\- `risk`

\- `analytics`

\- `audit`



La separación lógica de esquemas facilita la organización de los datos, pero no debe confundirse con una política completa de control de acceso por roles.



\## 6. Seguridad de Kafka



Kafka distribuye los eventos transaccionales, las señales de riesgo y las decisiones.



Los topics principales son:



\- `bank.transactions.v1`

\- `bank.risk-signals.v1`

\- `bank.decisions.v1`

\- `bank.dlq.v1`



La configuración actual está orientada al entorno local de demostración.



No se debe asumir que el entorno dispone de autenticación SASL, cifrado TLS, autorización granular mediante ACL o cifrado de datos en reposo, salvo que esos controles se configuren y verifiquen expresamente.



Para un despliegue productivo sería necesario definir y probar estos controles.



\## 7. Seguridad de los servicios y puertos



Las interfaces locales principales son:



| Servicio | Puerto |

|---|---:|

| Grafana | 3000 |

| Flink Dashboard | 8081 |

| Kafka | 9092 |

| PostgreSQL | 5433 |



Los puertos deben exponerse únicamente cuando sean necesarios para el funcionamiento y la demostración.



Se recomienda:



\- Mantener los servicios en el entorno local.

\- Evitar publicar puertos hacia redes externas sin necesidad.

\- Utilizar contraseñas adecuadas para las interfaces administrativas.

\- No compartir accesos administrativos en capturas.

\- Revisar las reglas de firewall del equipo.



La publicación local de un puerto no equivale a una configuración segura para Internet.



\## 8. Seguridad de los datos



BankShield utiliza transacciones sintéticas para simular escenarios financieros.



Los datos de demostración permiten desarrollar y probar los flujos sin utilizar información de clientes reales.



Se recomienda mantener las siguientes prácticas:



\- No incorporar extractos bancarios reales.

\- No utilizar datos personales identificables.

\- Evitar incluir números de tarjetas reales.

\- Utilizar identificadores sintéticos.

\- No publicar registros que contengan credenciales.

\- Revisar los archivos antes de incorporarlos al repositorio.



Las etiquetas sintéticas de fraude se utilizan para análisis retrospectivo y no representan confirmaciones emitidas por una entidad financiera.



\## 9. Seguridad del repositorio



El repositorio debe conservar el código, documentación y configuración de ejemplo, excluyendo archivos locales sensibles.



Entre los elementos que deben revisarse antes de publicar se encuentran:



\- `.env`

\- Credenciales y contraseñas.

\- Archivos temporales.

\- Bases de datos locales.

\- Logs con información sensible.

\- Archivos de configuración personal.

\- Datos que no formen parte de la demostración pública.



El archivo `.gitignore` debe contemplar los elementos locales y sensibles que no deben versionarse.



La revisión de archivos antes de cada publicación es una medida adicional para reducir el riesgo de exposición accidental.



\## 10. Riesgos identificados



| Riesgo | Consecuencia potencial | Medida recomendada |

|---|---|---|

| Publicación de `.env` | Exposición de credenciales | Mantenerlo fuera del repositorio. |

| Contraseñas débiles | Acceso no autorizado | Utilizar credenciales robustas. |

| Puertos expuestos | Acceso externo no deseado | Restringir exposición de servicios. |

| Datos reales en pruebas | Exposición de información personal | Utilizar datos sintéticos. |

| Secretos en código | Filtración de credenciales | Separar configuración y código. |

| Capturas con credenciales | Divulgación accidental | Revisar imágenes antes de publicarlas. |

| Dependencias vulnerables | Riesgo en componentes | Revisar y actualizar dependencias. |



\## 11. Controles pendientes para un escenario productivo



La arquitectura actual es local y demostrativa.



Para una evolución hacia un entorno financiero productivo sería necesario evaluar:



\- Autenticación y autorización centralizadas.

\- Gestión segura y rotación de secretos.

\- Cifrado de comunicaciones.

\- Cifrado de datos almacenados.

\- Control de acceso basado en roles.

\- Auditoría de accesos y operaciones.

\- Gestión de vulnerabilidades.

\- Revisión de dependencias.

\- Políticas de retención de datos.

\- Monitoreo de seguridad.

\- Pruebas de penetración.

\- Plan de respuesta a incidentes.



Estos controles se consideran requisitos de evolución y no deben presentarse como implementados actualmente.



\## 12. Consideraciones de cumplimiento



BankShield no procesa datos financieros reales y no pretende demostrar cumplimiento regulatorio de una entidad financiera.



Su finalidad es técnica y educativa: demostrar una arquitectura de ingeniería de datos aplicada a detección de fraude y análisis de riesgo.



Cualquier uso futuro con datos reales requeriría una evaluación legal, regulatoria, de privacidad y de seguridad específica.



\## 13. Conclusión



La seguridad de BankShield se fundamenta en la separación entre código y configuración, el manejo responsable de credenciales, el uso de datos sintéticos y la restricción de exposición de servicios locales.



La documentación también identifica los controles adicionales necesarios para evolucionar hacia un entorno productivo.



Esta delimitación permite presentar el proyecto con transparencia, evitando atribuirle certificaciones o mecanismos de seguridad que no han sido implementados y verificados.



\*\*BANKSHIELD — Real-Time Banking Fraud Detection \& Risk Analytics\*\*



\*An Open-Source, Zero-Java Streaming Platform for Financial Transaction Intelligence.\*

