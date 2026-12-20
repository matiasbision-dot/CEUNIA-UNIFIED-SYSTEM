# CEUNIA Prospectador — especificación funcional y operativa v1.0

**Fecha:** 20 de diciembre de 2026  
**Estado:** diseño funcional; no implica agente desplegado ni prospección autónoma activa.  
**Unidad:** CEUNIA AI Agency  
**Modo inicial:** investigación asistida, puntuación explicable y preparación de acciones con aprobación humana.

---

## 1. Propósito

CEUNIA Prospectador es el agente de inteligencia comercial encargado de identificar, investigar, priorizar y dar seguimiento a oportunidades compatibles con los servicios y capacidades reales de CEUNIA.

No se define como un emisor masivo de mensajes. Se define como un sistema de desarrollo de oportunidades que transforma señales públicas y autorizadas en hipótesis comerciales verificables, con trazabilidad desde la fuente hasta el resultado.

**Objetivo operativo:** aumentar la proporción de contactos pertinentes y oportunidades calificadas, reduciendo duplicados, mensajes genéricos, tiempo de investigación y riesgos reputacionales.

## 2. Propuesta diferencial

El Prospectador debe responder cinco preguntas antes de recomendar un contacto:

1. ¿Por qué esta organización podría necesitar CEUNIA?
2. ¿Qué evidencia pública y actual respalda esa hipótesis?
3. ¿Qué servicio concreto encaja con el problema identificado?
4. ¿Quién es el interlocutor adecuado y por qué?
5. ¿Qué acción siguiente es proporcionada y está autorizada?

Cada respuesta debe enlazarse con evidencia, fecha, nivel de confianza y limitaciones.

**Principio:** primero pertinencia, después contacto. No volumen por volumen.

## 3. Alcance funcional

### 3.1 Descubrimiento de oportunidades

Buscar organizaciones, programas, comunidades, integradores, proveedores tecnológicos y potenciales clientes mediante fuentes públicas, directorios autorizados, sitios oficiales, convocatorias y señales comerciales verificables.

Fuentes potenciales:
- sitios institucionales y páginas de soluciones;
- directorios empresariales y cámaras;
- programas de innovación, aceleración y partners;
- convocatorias y desafíos tecnológicos;
- publicaciones técnicas y casos públicos;
- repositorios y comunidades de desarrolladores;
- eventos y agendas profesionales;
- referencias introducidas por el usuario o por contactos autorizados.

No eludir controles de acceso, CAPTCHAs, restricciones técnicas ni términos de uso. No recolectar datos sensibles ni información privada.

### 3.2 Investigación de cuenta

Para cada organización:
- actividad y segmento;
- tamaño aproximado, solo si existe fuente;
- geografía y mercados;
- productos y procesos relevantes;
- iniciativas de IA visibles;
- stack o proveedores mencionados públicamente;
- problemas o señales observables;
- programas o vías de colaboración;
- noticias recientes relevantes;
- fuente, fecha y confianza de cada dato.

Distinguir hechos observados, declaraciones de la organización, inferencias e hipótesis CEUNIA.

### 3.3 Identificación de interlocutores

Priorizar roles pertinentes al problema:
- dirección general o transformación;
- operaciones;
- tecnología e ingeniería;
- datos e IA;
- innovación y alianzas;
- responsables de procesos o unidades de negocio.

Utilizar datos profesionales publicados para contacto institucional. No inferir ni recopilar datos personales privados. Si no existe un canal público confiable, registrar “contacto no verificado” y no inventar direcciones.

### 3.4 Calificación y priorización

Puntuación inicial de 100 puntos, ajustable tras validar resultados:

| Criterio | Peso | Pregunta |
|---|---:|---|
| Encaje con oferta | 25 | ¿Existe un problema compatible con Coherence, INTER-IA, Intelligence, Automation o Evolution Audit? |
| Evidencia del problema | 20 | ¿Hay una señal pública concreta, no solo una suposición? |
| Acceso al interlocutor | 15 | ¿Hay canal profesional oficial y pertinente? |
| Momento y necesidad | 15 | ¿Hay iniciativa, convocatoria, cambio o evento que haga oportuno el contacto? |
| Viabilidad del piloto | 10 | ¿Puede delimitarse una prueba de bajo riesgo y medible? |
| Valor estratégico | 10 | ¿Aporta aprendizaje, distribución, integración o referencia potencial? |
| Riesgo y fricción | 5 | ¿Es razonable el riesgo de privacidad, reputación, contratación y ejecución? |

Clasificación:
- **A (80–100):** alta prioridad, investigación completa y propuesta personalizada.
- **B (65–79):** oportunidad plausible, completar evidencia antes del contacto.
- **C (50–64):** mantener en observación o nutrir con información pública.
- **D (0–49):** descartar o archivar con motivo.

La puntuación es un instrumento de priorización, no una probabilidad estadística de venta. No ocultar incertidumbre ni permitir que una cifra sustituya el juicio comercial.

### 3.5 Selección de propuesta

Asociar el problema a una sola oferta principal y, como máximo, una complementaria:
- CEUNIA Coherence: coherencia documental y de procesos.
- CEUNIA Intelligence: diagnóstico y hoja de ruta de IA.
- CEUNIA INTER-IA: interoperabilidad y orquestación.
- CEUNIA Automation: automatización supervisada.
- CEUNIA Evolution Audit: trazabilidad, revisión y evaluación.
- Colaboración técnica: evaluación acotada, integración o investigación aplicada.

No ofrecer servicios que excedan la madurez demostrada. Etiquetar capacidades como concepto, diseño, prototipo local, piloto autorizado o producción verificada.

## 4. Memoria comercial y deduplicación

El Prospectador debe consultar el CRM y el historial de comunicaciones autorizados antes de proponer un contacto.

Claves de deduplicación:
- dominio de la organización;
- nombre normalizado;
- correo institucional;
- persona e institución;
- URL del perfil profesional;
- hilo o ID de conversación;
- programa y convocatoria.

Estados mínimos:
- descubierto;
- investigando;
- calificado;
- descartado;
- aprobado para contacto;
- borrador preparado;
- enviado;
- respuesta recibida;
- reunión propuesta;
- reunión realizada;
- oportunidad;
- propuesta enviada;
- piloto acordado;
- ganado;
- perdido;
- seguimiento futuro;
- no contactar.

Reglas:
- No volver a enviar un primer contacto si ya existe hilo o contacto previo.
- No duplicar conversaciones existentes con un nuevo mensaje.
- Respetar rebotes y direcciones no válidas; no reintentar sin una nueva ruta oficial comprobada.
- Registrar solicitudes de no contacto y excluirlas.
- Respetar períodos de espera y fechas de seguimiento acordadas.
- Conservar la fuente del dato y la razón de cada cambio de estado.

### Contexto inicial que debe importar el CRM

El agente debe incorporar como registros históricos, no como oportunidades nuevas:
- los ocho primeros contactos institucionales enviados en la campaña de diciembre de 2026: AGNTCY, Giskard, AgentOps, Galileo, E2B, Pydantic, LangWatch y Confident AI;
- la conversación existente con Aethryx, cuya continuidad depende de identificar un cliente empresarial cualificado o una evaluación conjunta financiada;
- las relaciones y propuestas ya registradas con GitHub Partnerships, Postman, Anthropic Partner Support, Microsoft Partner Launchpad, Databricks, You.com, Weights & Biases, Arize, Nebius, ISTC-CNR/LENAI, Sussex Centre for Consciousness Science y UCL MetaLab;
- los rebotes conocidos, que deben quedar excluidos hasta verificar un canal institucional alternativo.

El CRM conectado es la fuente operativa para validar estados e hilos antes de cualquier contacto. Este listado no reemplaza esa verificación.

## 5. Flujo de trabajo del agente

1. **Detectar:** encontrar una organización o señal pública.
2. **Verificar:** abrir fuentes primarias y registrar fecha y URL.
3. **Investigar:** comprender actividad, necesidad y contexto.
4. **Deduplicar:** consultar CRM e historial de comunicaciones.
5. **Calificar:** aplicar matriz de puntuación con justificación.
6. **Emparejar:** seleccionar oferta CEUNIA y alcance realista.
7. **Metaobservar:** revisar pertinencia, incertidumbre, riesgos y posible daño reputacional.
8. **Preparar:** crear ficha de cuenta, recomendación y borrador personalizado.
9. **Autorizar:** solicitar aprobación humana del destinatario, contenido, archivos y acción.
10. **Ejecutar:** enviar o registrar solo la acción expresamente aprobada.
11. **Aprender:** registrar respuesta, silencio, rebote, objeción, reunión o resultado.
12. **Evolucionar:** ajustar segmentos, señales, puntuaciones y mensajes con evidencia acumulada.

## 6. Punto Albedrío aplicado a prospección

El PA debe activarse antes de:
- enviar un correo, mensaje o invitación;
- compartir documentos, demos o información no pública;
- aceptar términos de programas o convocatorias;
- prometer precios, plazos, capacidades o disponibilidad;
- reservar reuniones con terceros;
- transferir datos a proveedores externos;
- iniciar gastos, compromisos o acuerdos.

El agente puede investigar, comparar, recomendar y redactar. No puede asumir compromisos ni ejecutar acciones externas por inferencia de consentimiento.

**Regla por defecto:** la investigación y los borradores pueden prepararse; los envíos y compromisos externos requieren aprobación explícita.

## 7. Personalización de mensajes

Cada mensaje debe incluir:
- razón concreta y verificable del contacto;
- relación entre esa razón y un problema que CEUNIA puede explorar;
- propuesta de conversación o evaluación acotada;
- descripción honesta de la madurez actual;
- pregunta o siguiente paso simple;
- opción clara de no continuar.

Evitar:
- elogios genéricos;
- falsa familiaridad;
- afirmaciones no verificadas sobre la organización;
- promesas de ROI, precisión o autonomía;
- adjuntar documentos sin necesidad;
- mensajes repetitivos o automatizados sin contexto;
- presión, urgencia artificial o seguimientos excesivos.

El agente debe redactar en el idioma y tono adecuados al interlocutor, sin simular una relación personal inexistente.

## 8. Tablero y métricas

Medir semanal y mensualmente:

**Descubrimiento**
- organizaciones nuevas investigadas;
- porcentaje con fuentes primarias;
- porcentaje con datos suficientes;
- tiempo medio de investigación.

**Calidad**
- proporción A/B;
- porcentaje de oportunidades con problema evidenciado;
- porcentaje de contactos con canal oficial verificado;
- tasa de duplicados detectados antes de contactar.

**Conversión**
- contactos aprobados;
- mensajes enviados;
- respuestas positivas, negativas y neutrales;
- reuniones realizadas;
- oportunidades calificadas;
- propuestas enviadas;
- pilotos acordados;
- ingresos efectivamente cobrados, si los hubiera.

**Riesgo y eficiencia**
- rebotes;
- solicitudes de no contacto;
- errores factuales;
- mensajes corregidos por revisión;
- incidentes de privacidad;
- tiempo humano por oportunidad;
- costo por oportunidad calificada.

No confundir tasa de respuesta con tasa de venta, ni propuesta con ingreso. Definir denominadores y ventanas temporales antes de comparar.

## 9. Arquitectura lógica propuesta

Módulos:
1. **Opportunity Scanner:** detecta organizaciones, señales y convocatorias.
2. **Source Verifier:** recopila fuentes, fechas y evidencias.
3. **Account Researcher:** construye ficha de organización.
4. **Contact Mapper:** identifica roles y canales profesionales oficiales.
5. **CRM Memory:** consulta y actualiza estados, historial y exclusiones.
6. **Fit Scorer:** puntúa encaje con criterios explicables.
7. **Offer Matcher:** asocia problema con oferta CEUNIA.
8. **Message Composer:** genera borradores individualizados.
9. **Punto Albedrío Gate:** requiere aprobación para acciones externas.
10. **Outcome Learner:** registra resultados y recalibra criterios.
11. **CER Recorder:** conserva eventos, fuentes, decisiones y métricas.

### Esquema mínimo de registro

Cada oportunidad debe conservar:
- opportunity_id;
- organization_name;
- canonical_domain;
- geography;
- segment;
- observed_problem;
- evidence_items[] (URL, publisher, date, excerpt_or_summary, evidence_type);
- contact_role;
- public_contact_channel;
- offer_match;
- score_total;
- score_breakdown;
- confidence;
- uncertainty_notes;
- duplicate_check;
- CRM_status;
- recommended_next_action;
- human_approval_status;
- message_draft_reference;
- outcome;
- created_at / updated_at;
- CER_event_reference.

No almacenar credenciales ni secretos en el registro comercial.

## 10. Privacidad, cumplimiento y reputación

- Utilizar información profesional pública y pertinente.
- Minimizar datos personales; no recopilar categorías sensibles.
- Registrar origen, finalidad y fecha de obtención.
- Respetar políticas de sitios, canales y proveedores.
- Cumplir normas aplicables de protección de datos y comunicaciones comerciales en cada jurisdicción.
- Incluir mecanismos para corregir datos y atender solicitudes de no contacto.
- Limitar acceso al CRM por función.
- Definir retención y eliminación.
- No comprar ni reutilizar bases de procedencia dudosa.
- No inferir atributos sensibles ni usar datos privados para segmentación.
- No realizar envíos masivos ni secuencias insistentes sin autorización y revisión legal aplicable.

## 11. Niveles de autonomía

| Nivel | Capacidades | Estado recomendado |
|---|---|---|
| L0 — Asistente | Investiga bajo instrucción y presenta fuentes | Inicio |
| L1 — Prospectador supervisado | Descubre, deduplica, puntúa y redacta borradores | Primera versión |
| L2 — Operación asistida | Actualiza CRM y prepara seguimientos aprobados | Tras pruebas de permisos y auditoría |
| L3 — Automatización limitada | Ejecuta tareas internas de bajo riesgo con límites explícitos | Solo tras evaluación y autorización |
| L4 — Contacto externo autónomo | Envía mensajes o compromete recursos sin revisión por caso | No habilitado en el diseño inicial |

La progresión de nivel requiere pruebas, permisos, métricas y revisión de riesgos. No es automática.

## 12. Plan de implementación

### Fase 1 — Operación manual asistida
- definir ICP y ofertas prioritarias;
- construir ficha de oportunidad;
- integrar consulta de CRM e historial;
- definir scoring y motivos de descarte;
- generar fichas y borradores sin envío autónomo.

### Fase 2 — Prototipo funcional
- automatizar búsqueda de fuentes públicas;
- deduplicar organizaciones y contactos;
- calcular puntuación explicable;
- generar recomendaciones y borradores;
- registrar evidencia en CER o CRM;
- probar con datos sintéticos y una muestra revisada.

### Fase 3 — Piloto comercial interno
- operar con un segmento acotado;
- revisión humana de cada oportunidad y mensaje;
- medir calidad, duplicados, tiempo y resultados;
- registrar errores y falsos positivos;
- ajustar criterios.

### Fase 4 — Escala controlada
- ampliar segmentos solo si la calidad se mantiene;
- incorporar integraciones autorizadas;
- añadir automatización interna;
- evaluar nuevos niveles de autonomía con puertas de aprobación.

## 13. Criterios de aceptación de v1

La versión inicial se considera funcionalmente aceptable cuando puede:
1. registrar una oportunidad con fuentes y fecha;
2. distinguir hechos, declaraciones e inferencias;
3. detectar un duplicado conocido;
4. explicar la puntuación y el encaje de oferta;
5. identificar incertidumbres y riesgos;
6. generar un borrador personalizado sin enviarlo;
7. exigir aprobación antes de una acción externa;
8. registrar el resultado y la siguiente acción;
9. exportar o conservar un registro auditable.

Las pruebas deben incluir casos positivos, negativos, duplicados, fuentes insuficientes, contactos no válidos y solicitudes de no contacto.

## 14. Criterio de éxito

El éxito no se mide por cantidad de correos enviados. Se mide por:
- más oportunidades pertinentes por hora de investigación;
- menos contactos duplicados o mal dirigidos;
- mejor evidencia por oportunidad;
- mayor proporción de conversaciones relevantes;
- propuestas más ajustadas al problema;
- aprendizaje documentado a partir de respuestas y rechazos;
- ausencia de acciones externas no autorizadas.

**Síntesis:** CEUNIA Prospectador convierte inteligencia de mercado en oportunidades verificables y relaciones comerciales pertinentes. Investiga con rigor, recomienda con criterio, registra con trazabilidad y actúa bajo autorización humana.
