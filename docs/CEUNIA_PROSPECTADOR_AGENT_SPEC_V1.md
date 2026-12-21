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


---

# Anexo de optimización funcional — v1.1

**Objetivo del anexo:** convertir la especificación conceptual en un diseño funcional verificable, modular y preparado para implementación incremental. Este anexo amplía la v1.0; no declara que los módulos estén desplegados.

## 15. Principios de diseño y decisiones comparativas

El Prospectador combina capacidades que en el mercado suelen estar separadas. No debe intentar reemplazar todos los sistemas especializados desde el primer día.

| Enfoque | Fortaleza habitual | Limitación habitual | Decisión CEUNIA |
|---|---|---|---|
| Base de datos/directorio de leads | Cobertura y filtros rápidos | Puede carecer de contexto real, actualidad o trazabilidad suficiente | Usar como fuente auxiliar, nunca como verdad única |
| Secuencia de outbound masivo | Volumen y cadencias | Riesgo de mensajes genéricos, fatiga y reputación | No adoptar como núcleo |
| CRM tradicional | Historial, pipeline y propiedad de registros | No investiga ni interpreta por sí solo la necesidad | Mantenerlo como registro operativo |
| Investigación manual | Juicio contextual y flexibilidad | Costosa, difícil de escalar y reproducir | Automatizar tareas repetibles, conservar revisión |
| Agente autónomo de prospección | Puede encadenar investigación y acciones | Errores encadenados, opacidad y riesgo de ejecución | Empezar supervisado, con límites y trazabilidad |
| Inteligencia comercial CEUNIA | Une evidencia, oferta, PA, CRM y aprendizaje | Requiere integración y validación gradual | Arquitectura objetivo |

**Conclusión:** CEUNIA no compite por tener la lista más grande ni por enviar más mensajes. Compite por convertir señales verificables en decisiones comerciales justificadas. El CRM debe seguir siendo el registro de referencia; el Prospectador aporta inteligencia y flujo de trabajo.

## 16. Catálogo funcional detallado

Cada función tiene contrato explícito. Las salidas deben ser estructuradas y conservar referencias a fuentes y eventos CER.

### F01 — Definición y mantenimiento del mercado objetivo (ICP)

- **Propósito:** establecer qué organizaciones tienen mayor probabilidad razonable de beneficiarse de una oferta CEUNIA.
- **Entradas:** servicios disponibles, casos demostrables, geografía, tamaño/sector deseado, capacidad de entrega y restricciones.
- **Proceso:** segmentar por problema y proceso, no solo por industria; definir señales positivas, señales negativas y condiciones mínimas.
- **Salida:** perfiles ICP versionados, con hipótesis y evidencia que los respalda.
- **Control:** no ampliar segmentos por intuición sin registrar hipótesis y prueba.
- **Métrica:** proporción de oportunidades calificadas por segmento y horas invertidas.

### F02 — Exploración de señales y descubrimiento

- Detectar organizaciones, eventos, convocatorias, cambios tecnológicos, búsquedas de proveedores, iniciativas de IA, expansión y problemas publicados.
- Clasificar cada señal por tipo, fecha, fuente, alcance y posible relación con una oferta.
- Distinguir señal activa, señal histórica y señal débil.
- No convertir una mención genérica de IA en evidencia de necesidad de compra.
- **Salida:** señal candidata con URL, fecha observada, fecha del hecho, tipo y justificación.

### F03 — Verificación de fuentes y evidencia

- Prioridad de fuentes: documentación oficial y publicaciones primarias; luego fuentes sectoriales fiables; finalmente fuentes secundarias para contexto.
- Registrar editor, URL, fecha de publicación, fecha de consulta, fragmento o resumen, tipo de evidencia y confianza.
- Detectar contradicciones, contenido duplicado y páginas sin fecha.
- Marcar afirmaciones no corroboradas como tales.
- **Salida:** paquete de evidencia por oportunidad, con estado corroborado, declarado, inferido o no verificado.
- **Control:** una fuente secundaria aislada no debe sostener una afirmación crítica sobre una empresa.

### F04 — Investigación de cuenta

Construir un perfil conciso:
- qué hace la organización y a quién sirve;
- procesos que podrían beneficiarse;
- iniciativas tecnológicas observables;
- señales de necesidad, oportunidad o fricción;
- escala y geografía solo cuando haya fuentes;
- contexto de compra y posibles restricciones;
- hipótesis de valor CEUNIA;
- incógnitas que requieren conversación.

**Salida:** ficha de cuenta de una página, con hechos separados de inferencias.

### F05 — Mapa de actores y canal institucional

- Identificar el rol que sufre, administra, financia o decide sobre el problema.
- Diferenciar usuario del proceso, responsable operativo, referente técnico, sponsor y comprador económico.
- Preferir canales institucionales publicados y formularios oficiales.
- Registrar el grado de verificación del canal.
- No deducir direcciones de correo ni recopilar información privada.
- **Salida:** mapa de roles, canal público y razón de pertinencia. El nombre de una persona solo se incorpora si su función profesional pública es relevante.

### F06 — Memoria CRM, historial y deduplicación

- Consultar antes de crear una oportunidad o proponer un contacto.
- Normalizar dominios, nombres, identificadores, personas, canales, hilos y programas.
- Detectar duplicados exactos y probables; nunca fusionar automáticamente casos ambiguos.
- Mantener estados, responsable, fecha de próxima acción, fuente y motivo de cambio.
- Respetar no contactar, rebotes, pausas y relaciones preexistentes.
- **Salida:** decisión de deduplicación (nuevo, existente, posible duplicado, bloqueado) con explicación.
- **Control:** el estado de exclusión prevalece sobre cualquier puntuación.

### F07 — Calificación comercial y priorización

La puntuación anterior se mejora para evitar premiar el simple acceso a un contacto. Se propone una matriz de 100 puntos:

| Criterio | Peso | Evidencia esperada |
|---|---:|---|
| Encaje con ICP y oferta | 20 | Problema y proceso compatibles con una oferta concreta |
| Evidencia de necesidad | 20 | Señal primaria, específica y verificable |
| Urgencia y momento | 15 | Evento, iniciativa, plazo o cambio vigente |
| Viabilidad de piloto | 15 | Alcance acotable, datos disponibles y resultado medible |
| Acceso institucional | 10 | Canal oficial y rol pertinente |
| Capacidad de compra | 10 | Indicadores públicos o confirmados de presupuesto, proceso o patrocinio |
| Valor estratégico | 5 | Aprendizaje, integración o referencia plausible |
| Preparación de entrega CEUNIA | 5 | Capacidad, recursos y madurez suficientes |

Bandas iniciales: A 80–100; B 65–79; C 50–64; D menos de 50. Son umbrales provisionales que deberán calibrarse con resultados reales.

**Reglas de puntuación:**
- Cada criterio recibe valor, justificación y evidencia asociada.
- Si falta evidencia, no se presume una puntuación alta: se marca desconocido y se reduce el valor sustentable.
- La confianza de la evidencia se informa por separado del puntaje comercial.
- No presentar el puntaje como probabilidad de cierre.
- Mantener historial de cambios de puntuación y de la versión de la matriz.

**Puertas de riesgo independientes:** no contactar si hay solicitud de no contacto, canal no legítimo, datos obtenidos de forma impropia, conflicto de interés no resuelto, riesgo jurídico relevante o capacidad insuficiente para cumplir lo ofrecido. Estos controles no se compensan con puntos.

### F08 — Emparejamiento de problema y oferta

- Seleccionar una oferta principal y, como máximo, una complementaria.
- Describir problema, resultado esperado, alcance, dependencias y exclusiones.
- Verificar la madurez de la capacidad antes de recomendarla.
- Proponer alternativa de menor alcance si el piloto completo no es viable.
- **Salida:** mapa problema → servicio → entregable → métrica → limitación.

### F09 — Diseño de piloto y caso de valor

- Formular una hipótesis comprobable.
- Definir línea de base, resultado observable, muestra, plazo estimado y responsables.
- Identificar datos requeridos, permisos, seguridad y dependencias.
- Separar beneficio esperado de beneficio demostrado.
- **Salida:** ficha de piloto preliminar, sin compromiso comercial ni precio inventado.

### F10 — Composición y revisión de mensajes

- Redactar un mensaje breve basado en una señal real.
- Explicar por qué se contacta a esa organización y qué problema se propone explorar.
- Adaptar idioma y tono sin fingir familiaridad.
- Incluir una acción siguiente simple y salida respetuosa.
- Generar variantes solo cuando aporten una diferencia estratégica clara.
- Ejecutar una revisión factual y reputacional antes de mostrar el borrador.
- **Salida:** borrador, fuentes que respaldan sus afirmaciones, destinatario/canal y lista de afirmaciones que requieren validación.

### F11 — Punto Albedrío y autorización

Antes de una acción externa, presentar una tarjeta de decisión con:
1. acción propuesta;
2. destinatario y canal;
3. evidencia y motivo;
4. contenido íntegro y archivos;
5. riesgos e incertidumbres;
6. consecuencia esperada;
7. opciones: aprobar, editar, posponer o rechazar.

La aprobación debe ser específica para esa acción y versión del contenido. Una aprobación no autoriza otros destinatarios, mensajes, adjuntos, gastos ni compromisos. Registrar quién autorizó, cuándo, qué versión y qué acción.

### F12 — Ejecución controlada

- Ejecutar únicamente acciones expresamente aprobadas y técnicamente disponibles.
- Antes de enviar, repetir la comprobación de duplicados, exclusiones y destinatario.
- Aplicar límites de frecuencia y pausas.
- Capturar ID de mensaje/hilo, resultado técnico y fecha.
- Si el envío falla, no reintentar automáticamente sin clasificar el error.
- **Salida:** comprobante de ejecución o fallo; nunca declarar enviado si solo se creó un borrador.

### F13 — Gestión de respuestas y oportunidades

Clasificar respuestas: interés, rechazo, derivación, consulta, fuera de oficina, rebote, solicitud de no contacto o sin respuesta.
- Extraer compromisos y tareas, pero no aceptar condiciones ni prometer fechas o precios.
- Proponer siguiente acción con plazo y justificación.
- Actualizar el CRM solo con datos observados.
- **Salida:** resumen de respuesta, estado, siguiente acción propuesta y necesidad de aprobación.

### F14 — Aprendizaje y calibración

- Analizar resultados por segmento, señal, oferta, canal y versión del mensaje.
- Comparar cohortes con ventanas y denominadores consistentes.
- Investigar falsos positivos, falsos negativos, rechazos y oportunidades estancadas.
- Ajustar pesos solo con muestra suficiente y registrar la versión anterior.
- No aprender de una sola respuesta como si fuera una regla universal.
- **Salida:** informe de aprendizaje con evidencia, cambio propuesto, impacto esperado y prueba de regresión.

### F15 — CER, auditoría y observabilidad

Registrar eventos inmutables o con historial de versiones:
- oportunidad descubierta;
- fuente añadida o invalidada;
- puntuación calculada;
- duplicado detectado;
- recomendación creada;
- PA solicitado y resuelto;
- borrador creado/editado;
- acción autorizada, ejecutada o fallida;
- respuesta recibida;
- cambio de estado;
- aprendizaje y cambio de política.

Cada evento debe tener identificador, fecha, actor/sistema, objeto, versión, resultado y referencias. No guardar secretos ni contenido personal innecesario en CER. Los datos comerciales y las huellas de auditoría deben tener políticas de acceso y retención definidas.

### F16 — Administración, políticas y configuración

- Gestionar perfiles ICP, ofertas, pesos, umbrales, exclusiones, límites de frecuencia y permisos.
- Versionar configuraciones y permitir reversión.
- Mantener registro de quién cambió cada parámetro y por qué.
- Separar configuración de desarrollo, prueba y operación.
- Ningún cambio de política debe elevar autonomía o habilitar envíos sin autorización expresa.

## 17. Arquitectura recomendada: pipeline con puertas de control

Se recomienda un flujo secuencial-orquestado, no un enjambre de agentes independientes con permisos amplios.

1. **Orquestador Prospectador:** recibe objetivo, límites y presupuesto de investigación.
2. **Scanner:** detecta candidatos y señales.
3. **Verifier:** valida fuentes y actualidad.
4. **Researcher:** construye contexto de cuenta.
5. **Contact Mapper:** identifica roles y canales públicos.
6. **CRM Memory:** consulta historial y aplica deduplicación/exclusiones.
7. **Scorer:** calcula prioridad y confianza por separado.
8. **Offer/Pilot Matcher:** propone servicio y piloto.
9. **Composer + Reviewer:** prepara y revisa borrador.
10. **PA Gate:** espera decisión humana.
11. **Executor:** realiza solo la acción autorizada.
12. **Outcome Learner:** registra resultados y propone mejoras.
13. **CER Recorder:** registra el ciclo y sus evidencias.

**Comparación de patrones:**
- Un agente monolítico es más sencillo de prototipar, pero mezcla responsabilidades y dificulta auditar errores.
- Un enjambre multiagente ofrece especialización, pero aumenta coordinación, costo y superficie de riesgo.
- El pipeline modular con orquestador central ofrece mejor equilibrio inicial: módulos sustituibles, trazabilidad y permisos mínimos.

Cada módulo debe tener una interfaz clara, límites de tiempo/costo y un modo de fallo seguro. Si falla la verificación, el CRM o el control de exclusión, el proceso se detiene antes del contacto.

## 18. Modelo de datos ampliado

Entidades recomendadas:
- **Account:** organización, dominio canónico, sector, geografía, estado y propietario.
- **Signal:** tipo, texto resumido, fecha del hecho, fecha de detección y cuenta relacionada.
- **Evidence:** URL, editor, fecha, extracto/resumen, tipo, confianza, vigencia y estado de verificación.
- **ContactRoute:** rol, canal público, fuente, estado de verificación y restricciones.
- **Opportunity:** problema, oferta, etapa, score, confianza, incertidumbre y próxima acción.
- **Scorecard:** criterios, pesos, valores, justificaciones y versión.
- **Interaction:** canal, hilo/ID, fecha, contenido de referencia, estado y resultado.
- **Approval:** acción, versión exacta, aprobador, fecha, alcance y decisión.
- **Experiment:** hipótesis, segmento, variante, muestra, ventana y resultado.
- **AuditEvent:** evento CER, actor, objeto, fecha, versión y referencias.

No usar correo electrónico como identificador primario de una persona. No fusionar registros por similitud de nombre sin evidencia adicional.

## 19. Métricas operativas y definiciones

| Indicador | Definición operativa |
|---|---|
| Cobertura de evidencia primaria | Oportunidades con al menos una fuente primaria pertinente / oportunidades investigadas |
| Precisión de calificación | Oportunidades aceptadas por revisión comercial / oportunidades revisadas |
| Tasa de duplicado previo | Duplicados detectados antes de contacto / candidatos procesados |
| Integridad de canal | Contactos con canal institucional verificado / contactos propuestos |
| Tasa de aprobación | Borradores aprobados / borradores revisados |
| Tasa de respuesta | Respuestas recibidas / mensajes efectivamente entregados, por cohorte |
| Conversión a reunión | Reuniones realizadas / mensajes entregados |
| Conversión a oportunidad | Oportunidades aceptadas / reuniones realizadas |
| Conversión a propuesta | Propuestas enviadas / oportunidades aceptadas |
| Conversión a piloto | Pilotos acordados / propuestas enviadas |
| Costo por oportunidad calificada | Costos atribuibles / oportunidades aceptadas |
| Incidentes de control | Acciones externas no autorizadas; objetivo: cero |

Definir período, cohorte, denominador, exclusiones y fuente antes de publicar cualquier tasa. Separar resultados observados de estimaciones.

## 20. Plan de pruebas y criterios de salida

### Pruebas funcionales obligatorias
- organización nueva con fuentes primarias;
- organización conocida y duplicada;
- dominio similar pero entidad distinta;
- evidencia contradictoria o desactualizada;
- ausencia de canal institucional;
- contacto rebotado;
- solicitud de no contacto;
- señal que no implica necesidad comercial;
- alta puntuación con riesgo bloqueante;
- oferta no disponible o capacidad insuficiente;
- aprobación para un mensaje y rechazo para otro;
- fallo de envío y prevención de reintento duplicado;
- respuesta que contiene una solicitud de precio o compromiso;
- eliminación/corrección de dato y propagación de la restricción.

### Umbrales iniciales de aceptación técnica
- 100% de acciones externas sujetas a autorización específica.
- 100% de oportunidades publicadas internamente con fuente y fecha o etiqueta explícita de ausencia de evidencia.
- 100% de exclusiones conocidas aplicadas antes de recomendar contacto.
- 0 envíos en pruebas de borrador.
- 0 duplicados exactos enviados en el conjunto de regresión.
- Toda puntuación debe poder reconstruirse desde su scorecard versionado.

Los umbrales de calidad comercial (precisión, respuesta, reuniones y conversión) se fijarán después de obtener una línea de base; no inventar objetivos sin datos.

### Condiciones para avanzar de fase
- **Fase 1 a prototipo:** ICP, oferta y ficha de oportunidad aprobados.
- **Prototipo a piloto interno:** pruebas críticas superadas, CRM deduplicado y CER verificable.
- **Piloto a escala:** calidad estable en varias cohortes, costos conocidos, controles auditados y capacidad de entrega confirmada.
- **Cualquier aumento de autonomía:** evaluación independiente, permisos mínimos, mecanismo de parada y aprobación explícita.

## 21. Priorización de implementación

**P0 — imprescindible para un MVP seguro**
1. ICP y catálogo real de ofertas.
2. Descubrimiento de candidatos con fuentes.
3. Verificador y registro de evidencia.
4. Memoria CRM, deduplicación y exclusiones.
5. Scorecard explicable con confianza separada.
6. Emparejamiento oferta-problema.
7. Borrador con revisión factual.
8. Punto Albedrío.
9. Registro CER y exportación.

**P1 — mejora de productividad**
1. Mapa de roles.
2. Diseño de piloto y caso de valor.
3. Gestión estructurada de respuestas.
4. Tablero de métricas por cohorte.
5. Aprendizaje y calibración con control de versiones.

**P2 — escala**
1. Exploración programada de señales.
2. Integraciones adicionales autorizadas.
3. Enrutamiento por segmento y especialidad.
4. Automatización interna de bajo riesgo.
5. Evaluación de nuevos canales bajo políticas específicas.

## 22. Decisión de diseño consolidada

La versión optimizada adopta estas decisiones:
- CRM como registro de referencia; Prospectador como capa de inteligencia.
- Pipeline modular con orquestador, no enjambre autónomo abierto.
- Evidencia y confianza separadas de la puntuación comercial.
- Puertas de riesgo bloqueantes, no compensables con puntos.
- Un problema, una oferta principal y un piloto acotado por propuesta.
- PA específico por acción y por versión.
- Envío externo deshabilitado por defecto.
- Aprendizaje basado en cohortes y resultados observados.
- CER como rastro de decisiones y resultados, con minimización de datos.
- Madurez de cada capacidad declarada sin exageraciones.

**Estado:** diseño funcional ampliado v1.1, listo para revisión y posterior implementación por fases. No equivale a MVP desplegado, integración CRM operativa, validación comercial ni autorización de contacto.
