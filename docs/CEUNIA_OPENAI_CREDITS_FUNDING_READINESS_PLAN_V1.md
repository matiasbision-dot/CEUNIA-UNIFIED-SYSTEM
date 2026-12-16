# CEUNIA Ω | Estrategia de créditos y recursos para desarrollo de IA

**Versión:** 1.0  
**Fecha:** 16 de diciembre de 2026  
**Estado:** preparación de elegibilidad y evidencia; no implica solicitud presentada ni financiación concedida.

## 1. Objetivo

Priorizar las contribuciones de CEUNIA que aumenten de manera verificable la elegibilidad para programas de créditos API, apoyo a proyectos open source e investigación aplicada de OpenAI. El objetivo es financiar experimentación y desarrollo real, no producir documentación promocional sin un artefacto ejecutable.

## 2. Vías de financiación identificadas

### A. Codex for Open Source / Codex Open Source Fund

**Prioridad: primera vía a preparar.** OpenAI permite que mantenedores de proyectos open source activos soliciten seis meses de ChatGPT Pro con Codex, créditos API para tareas centrales de mantenimiento y acceso condicional a Codex Security. La selección considera uso significativo, adopción, importancia para el ecosistema y evidencia de mantenimiento activo. El formulario específico del Codex Open Source Fund anuncia hasta USD 25.000 en créditos API; es un máximo anunciado, no una concesión esperable ni garantizada.

**Qué debe demostrar CEUNIA:**
- repositorio público, mantenido y con actividad verificable;
- proyecto útil para el ecosistema, no solamente una propuesta conceptual;
- rol de mantenedor principal y capacidad de mantener el proyecto;
- uso previsto de créditos para flujos centrales del proyecto: revisión de PR, pruebas, mantenimiento, automatización, releases y desarrollo;
- README claro, instalación reproducible, licencia, roadmap, issues, releases y contribuciones documentadas;
- demostración funcional y métricas de uso/calidad.

**Contribuciones CEUNIA prioritarias para esta vía:**
1. CEUNIA INTER-IA: adaptadores y contratos interoperables de agentes.
2. CEUNIA Evolution Audit: evaluaciones reproducibles y regresión.
3. Punto Albedrío Benchmark: pruebas comparativas de deliberación previa a acciones.
4. MetaObserver: trazabilidad de herramientas, handoffs, errores, costos y resultados.
5. Automatización de mantenimiento del repositorio con Codex: tests, revisión de PR, changelog, documentación y releases, siempre con revisión humana.

**Riesgo de elegibilidad actual de CEUNIA:** el repositorio público y los documentos no demuestran por sí solos adopción significativa ni importancia para el ecosistema. Antes de aplicar, necesitamos una versión instalable, releases, documentación de contribución, uso externo verificable, issues atendidos, PRs revisados y un flujo real de mantenimiento asistido por Codex. Podemos aplicar explicando honestamente el valor emergente del proyecto, pero la probabilidad mejora con evidencia de uso y comunidad.

### B. Researcher Access Program

**Prioridad: alta solo si CEUNIA puede acreditar una afiliación elegible.** La información oficial vigente indica que los solicitantes deben mantener una vinculación activa con una institución académica, organización de investigación o entidad sin fines de lucro que realice investigación. OpenAI indica hasta USD 1.000 en créditos API, válidos por 12 meses, para proyectos aprobados. Las solicitudes se revisan en marzo, junio, septiembre y diciembre. Argentina debe verificarse en la lista vigente de países admitidos para la API antes de presentar.

**Pregunta de investigación recomendada:**
¿Puede un protocolo explícito de metaobservación y evaluación previa a la acción mejorar la selección de acciones, la calibración de incertidumbre y la trazabilidad de agentes, sin reducir indebidamente la utilidad ni aumentar rechazos innecesarios?

**Diseño del piloto:**
- comparar agente base frente a agente con Punto Albedrío consultivo;
- usar escenarios sintéticos y tareas reproducibles;
- medir acciones no deseadas, abstención/escalamiento, calidad de tarea, costo y latencia;
- evaluar coherencia longitudinal y capacidad de corrección ante nueva evidencia;
- publicar metodología, resultados negativos y positivos, limitaciones y artefactos.

**Entregables:**
- protocolo de investigación;
- benchmark y rúbrica;
- código reproducible;
- informe con resultados y limitaciones;
- declaración de datos, privacidad y ética.

**Condición crítica:** no presentar una solicitud individual como si cumpliera la afiliación requerida. Primero confirmar si CEUNIA tiene una entidad jurídica sin fines de lucro u organización de investigación elegible, o establecer una colaboración real con una institución académica/de investigación que asuma el rol correspondiente. No inventar afiliaciones, avales ni co-investigadores. Confirmar elegibilidad geográfica y requisitos en el formulario vigente.

### C. OpenAI for Startups

**Prioridad: condicionada a respaldo VC.** Startups respaldadas por determinados fondos VC asociados pueden acceder a créditos API, límites superiores y apoyo técnico. Se requiere código de referencia de un VC participante, descripción del producto y uso de API, empresa, contactos y datos básicos de financiación. Sin un VC participante que emita el código, esta ruta no está lista.

**Qué debe preparar CEUNIA:**
- producto identificable y caso de uso;
- demo y roadmap;
- plan de consumo de API y presupuesto;
- entidad/empresa y contacto de negocio válido, si corresponde;
- información real de financiación;
- verificar si existe un VC participante y obtener su código de referencia.

**No asumir:** que una empresa o proyecto puede acceder sin referencia VC, ni que CEUNIA cuenta actualmente con respaldo de un fondo asociado.

### D. Compartición voluntaria de datos y tokens promocionales

OpenAI permite que organizaciones elegibles opten voluntariamente por compartir feedback, evaluaciones, datos de fine-tuning o entradas y salidas de API. La documentación oficial indica que algunas organizaciones pueden calificar para tokens diarios complementarios, según lo que aparezca en su panel de Data Sharing.

**No tratarlo como subvención garantizada.** Antes de activar:
- revisar elegibilidad y límites exactos en el panel;
- evaluar confidencialidad, privacidad y propiedad intelectual;
- compartir solo datos sintéticos o expresamente autorizados;
- confirmar que el responsable de la organización aprueba el cambio;
- conservar registro de qué proyecto y datos se comparten.

### E. Beneficio API asociado a suscripciones elegibles

OpenAI documenta un beneficio de créditos API para determinadas suscripciones ChatGPT Pro y Business elegibles. Es independiente del uso incluido en ChatGPT y sujeto a elegibilidad, activación y límites. Debe comprobarse directamente en la cuenta; no se presupone disponibilidad para CEUNIA.

## 3. Orden de ejecución recomendado

| Orden | Acción | Evidencia necesaria | Resultado buscado |
|---|---|---|---|
| 1 | Preparar piloto PA Benchmark | Pregunta, metodología, código y baseline | Solicitud Researcher Access |
| 2 | Convertir INTER-IA/Evolution Audit en proyecto OSS usable | Instalación, tests, licencia, demo, releases | Solicitud Codex for Open Source |
| 3 | Integrar Codex en mantenimiento del repo | Workflows reproducibles con revisión humana | Justificación del uso de créditos |
| 4 | Preparar dossier startup | Producto, entidad, plan API, financiación | Evaluar VC partner route |
| 5 | Revisar Data Sharing y beneficio por suscripción | Capturas/estado del panel y evaluación de privacidad | Tokens complementarios si hay elegibilidad |

## 4. Plan de trabajo de 30 días

### Días 1–5: preparación del proyecto
- seleccionar un caso de uso acotado;
- documentar instalación, licencia, arquitectura y límites;
- definir línea base y métricas antes de ejecutar;
- preparar presupuesto de API por experimento.

### Días 6–12: demo y benchmark
- implementar PA en modo consultivo;
- registrar trazas y decisiones;
- ejecutar pruebas base y experimentales;
- conservar fallos y resultados negativos.

### Días 13–20: calidad open source
- automatizar tests, lint, revisión de PR y releases;
- publicar demo reproducible y documentación;
- crear issues y roadmap priorizado;
- demostrar mantenimiento activo y utilidad externa.

### Días 21–25: paquetes de solicitud
- dossier Researcher Access;
- dossier Codex Open Source Fund;
- estimación de consumo de API;
- declaración de privacidad, datos y propiedad intelectual.

### Días 26–30: presentación y seguimiento
- confirmar requisitos vigentes;
- presentar solicitudes que cumplan los criterios;
- registrar fecha, respuestas y condiciones;
- no contar créditos hasta que sean aprobados y acreditados.

## 5. Presupuesto y control de consumo

Antes de cada solicitud, CEUNIA debe presentar un presupuesto por experimento:
- modelos y endpoints previstos;
- volumen estimado de llamadas/tokens;
- número de ejecuciones y repeticiones;
- costos de pruebas, evaluación y desarrollo;
- límites por proyecto y alertas de gasto;
- criterios para detener, ampliar o rediseñar el experimento.

No se debe inflar el presupuesto. Solicitar lo necesario para un plan medible, con margen explicado.

## 6. Protección de propiedad intelectual y datos

- Separar código preexistente CEUNIA, contribuciones nuevas y dependencias de terceros.
- Verificar licencias y obligaciones de atribución.
- No publicar secretos, credenciales, prompts privados, datos personales ni datos de clientes.
- No compartir datos con OpenAI por defecto ni activar Data Sharing sin consentimiento informado del responsable.
- Revisar los términos del programa antes de enviar materiales.
- Mantener copia fechada de cada versión de la solicitud y de los términos aceptados.
- No asumir exclusividad, compensación, reconocimiento o adopción técnica.

El formulario del Codex Open Source Fund advierte que OpenAI puede desarrollar o recibir ideas similares de forma independiente y que la presentación no crea exclusividad. La estrategia de CEUNIA debe proteger su código, marcas, documentación preexistente y datos conforme a las licencias y términos aplicables.

## 7. Estado y criterios de verdad

| Elemento | Estado |
|---|---|
| Rutas de créditos identificadas | Documentadas a partir de páginas oficiales |
| Elegibilidad CEUNIA para cada programa | Pendiente de verificación |
| Proyecto PA Benchmark reproducible | Pendiente de implementación/validación |
| Proyecto open source con uso externo demostrado | Pendiente de evidencia |
| Solicitudes presentadas | Ninguna en este documento |
| Créditos aprobados o acreditados | Ninguno confirmado |

## 8. Fuentes oficiales

- OpenAI Codex for Open Source: https://developers.openai.com/community/codex-for-oss
- Codex Open Source Fund application: https://openai.com/form/codex-open-source-fund/
- OpenAI Researcher Access Program: https://openai.com/form/researcher-access-program/
- OpenAI for Startups: https://openai.com/business/why-openai/startups/
- API data sharing and complimentary tokens: https://help.openai.com/en/articles/10306912-sharing-feedback-evaluation-and-fine-tuning-data-and-api-inputs-and-outputs-with-openai
- API credits benefit for eligible subscriptions: https://help.openai.com/en/articles/20001626-api-credits-benefit-for-eligible-chatgpt-subscriptions

---

**Principio rector:** priorizar contribuciones que produzcan software utilizable, evaluación reproducible y beneficio verificable para el ecosistema. Los créditos son un medio para acelerar esos desarrollos, no una afirmación de validación externa de CEUNIA.
