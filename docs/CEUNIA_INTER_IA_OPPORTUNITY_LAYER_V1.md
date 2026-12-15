# CEUNIA INTER-IA Ω — Opportunity Layer v1.0

**Estado:** especificación arquitectónica propuesta. No representa un motor desplegado ni oportunidades verificadas en producción.  
**Dependencia:** CEUNIA ecosystem integration contracts v1.0.  
**Principio rector:** detectar y evaluar antes de recomendar; solicitar Punto Albedrío antes de ejecutar acciones con consecuencias.

## 1. Propósito

La Capa INTER-IA de Oportunidades identifica, estructura y prioriza oportunidades de creación de valor que surgen de la cooperación entre personas, organizaciones, agentes de IA, herramientas y servicios. Su función no es maximizar actividad ni automatizar decisiones indiscriminadamente: debe encontrar la intervención útil, reconocer cuándo conviene esperar y preservar la capacidad de decisión de las personas y sistemas participantes.

## 2. Alcance funcional

1. **Captura:** recibe señales autorizadas de necesidades, capacidades disponibles, fricciones, objetivos, cambios de contexto y recursos.
2. **Normalización:** convierte señales heterogéneas en registros comparables, con procedencia, fecha, ámbito y nivel de confianza.
3. **Descubrimiento:** propone oportunidades individuales, complementarias o emergentes por combinación de capacidades.
4. **Contraste multiagente:** solicita análisis independientes a agentes especializados y registra acuerdos, desacuerdos y evidencia.
5. **Evaluación:** estima valor potencial, esfuerzo, tiempo, riesgo, impacto, dependencia y reversibilidad.
6. **Punto Albedrío:** recomienda actuar, esperar, pedir información o abstenerse. No ejecuta ni concede autonomía.
7. **Orquestación:** tras autorización explícita y permisos válidos, deriva tareas a los adaptadores correspondientes.
8. **Medición y aprendizaje:** compara resultados observados con hipótesis y conserva aprendizajes, incluidos resultados negativos, en el clúster interno de aprendizaje.

## 3. Modelo de oportunidad

Cada oportunidad debe contener como mínimo:

- `opportunity_id`: identificador aleatorio no derivado de datos personales.
- `title` y `problem_statement`: descripción breve y verificable.
- `origin`: fuente, módulo o agente que detectó la señal.
- `evidence_refs`: referencias a evidencia autorizada; no copiar conversaciones privadas.
- `stakeholders`: roles o entidades necesarias, minimizando datos personales.
- `capabilities_needed` y `capabilities_available`.
- `value_hypothesis`: valor esperado y para quién.
- `effort_estimate`, `time_horizon`, `dependencies`.
- `risk_profile`: privacidad, seguridad, legal, reputación, operación y concentración.
- `confidence`: confianza calibrada y explicación de incertidumbre.
- `reversibility`: reversible, parcialmente reversible o irreversible.
- `status`: detected, enriched, under_review, eligible, approved, executing, measured, learned, rejected o deferred.
- `decision_record`: evaluación PA, responsable, alcance autorizado y expiración del permiso.
- `outcome_record`: resultado medido, desviaciones y aprendizaje.

No se asignará un valor económico como hecho cuando solo exista una hipótesis. Se distinguirán valor estimado, valor observado y valor realizado.

## 4. Taxonomía inicial

- **Eficiencia:** reducir tiempo, costo, errores o duplicación.
- **Ingresos:** nuevos productos, ventas, canales, alianzas o monetización.
- **Innovación:** nuevos servicios, combinaciones de capacidades o soluciones.
- **Conocimiento:** investigación, síntesis, aprendizaje y transferencia.
- **Experiencia:** mejorar accesibilidad, calidad, atención y satisfacción.
- **Resiliencia:** continuidad, redundancia, seguridad y reducción de dependencias.
- **Impacto:** beneficios sociales, ambientales o comunitarios verificables.

## 5. Evaluación y priorización

La priorización es multicriterio y explicable. Como punto de partida, cada dimensión se puntúa de 0 a 5, con evidencia y justificación:

- valor potencial y beneficiario;
- confianza de la evidencia;
- ajuste entre necesidad y capacidades;
- esfuerzo y tiempo hasta el primer resultado;
- riesgo e impacto negativo potencial;
- reversibilidad;
- costo de oportunidad y dependencias.

No se recomienda sumar todo en una puntuación opaca. La capa debe mostrar dimensiones, incertidumbre, supuestos y sensibilidad. Una oportunidad de alto valor con evidencia débil puede pasar a enriquecimiento, no directamente a ejecución. Una oportunidad de riesgo alto o daño potencial no mitigado debe quedar bloqueada o escalarse a revisión humana.

## 6. Protocolo INTER-IA multiagente

Roles sugeridos, intercambiables y no ligados a un proveedor:

- **Scout:** detecta señales y formula oportunidades candidatas.
- **Researcher:** busca evidencia y valida contexto.
- **Analyst:** modela valor, costos, escenarios y sensibilidad.
- **Risk Reviewer:** identifica riesgos, sesgos, externalidades y condiciones de bloqueo.
- **Synthesizer:** compara resultados, desacuerdos y evidencia faltante.
- **Metaobserver:** evalúa calidad del proceso, trazabilidad y necesidad de PA.

Reglas: separación de funciones cuando el riesgo lo justifique; ningún agente valida por sí solo su propia hipótesis; registrar versión de modelo, instrucciones operativas no sensibles, herramientas, fecha y referencias; tratar salidas externas como datos no confiables; no confundir consenso entre modelos con verdad.

## 7. Punto Albedrío y permisos

El motor PA emite una recomendación:

- `act`: avanzar solo si existe autorización explícita, permisos, presupuesto y condiciones satisfechas;
- `wait`: conservar la oportunidad y esperar una señal o condición;
- `ask`: solicitar el dato o consentimiento indispensable;
- `abstain`: no recomendar acción por evidencia insuficiente, conflicto o riesgo.

La recomendación PA no ejecuta operaciones. Las acciones externas requieren autorización por alcance, identidad autenticada, consentimiento, presupuesto, idempotencia cuando corresponda, verificación posterior y mecanismo de revocación. Pagos, contratación, publicación pública, acceso a datos sensibles y decisiones de alto impacto requieren confirmación humana específica.

## 8. Integraciones y límites de datos

La capa consume y entrega contratos normalizados a través del API Gateway y adaptadores. Integraciones posibles: GitHub para desarrollo; OpenAI y otros proveedores para capacidades de IA; Microsoft para productividad empresarial; Mercado Pago para flujos de cobro; PostHog/OpenTelemetry para métricas operativas minimizadas; n8n o Power Automate para automatización autorizada.

La disponibilidad de un adaptador no implica que la integración esté conectada, autenticada o desplegada. Cada proveedor debe pasar autorización, healthcheck, prueba de contrato y revocación.

**Prohibido enviar a analítica:** prompts, respuestas, texto libre, conversaciones, PII, credenciales, datos de pago, secretos, identificadores directos o contenido del clúster interno de aprendizaje. PostHog recibe únicamente eventos allowlisted y propiedades minimizadas, nunca el expediente completo de una oportunidad. Session Replay y autocapture permanecen desactivados por defecto.

## 9. Métricas

- oportunidades detectadas, enriquecidas y elegibles;
- proporción con evidencia suficiente;
- tasa de conversión por etapa;
- tiempo hasta primera validación y hasta resultado;
- valor estimado frente a valor observado/realizado;
- costo por oportunidad validada;
- precisión de estimaciones y calibración de confianza;
- tasa de falsos positivos y duplicados;
- recomendaciones PA act/wait/ask/abstain y resultados posteriores;
- incidentes, revocaciones, acciones no autorizadas (objetivo: cero);
- beneficio neto frente a costo, riesgo y externalidades.

No optimizar volumen de oportunidades como métrica aislada.

## 10. Ciclo de aprendizaje

**Observar → Normalizar → Descubrir → Contrastar → Evaluar → PA → Autorizar → Ejecutar → Medir → Aprender → Evolucionar.**

Los resultados negativos no se borran ni se publican como logros. Se preservan en el clúster interno de aprendizaje con causa, contexto, impacto, corrección y condición de reevaluación. Solo una capacidad que supere pruebas reproducibles podrá pasar a estado demostrado.

## 11. MVP recomendado

**MVP-01: oportunidades INTER-IA para PYMEs del comercio.**

Entrada: CSV autorizado de catálogo, ventas agregadas, inventario y consultas de clientes previamente anonimizadas.  
Salida: oportunidades priorizadas con evidencia, hipótesis de valor, costo/tiempo, riesgos, datos faltantes y recomendación PA.  
Acciones iniciales: solo recomendaciones y generación de tareas borrador; sin cambios automáticos de precios, compras, mensajes a clientes ni cobros.  
Validación: conjunto de casos etiquetados, evaluación ciega, comparación con línea base humana y registro de falsos positivos.

### Criterios de aceptación del MVP

1. Cada oportunidad tiene fuente, evidencia, fecha, confianza y responsable.
2. Los agentes pueden disentir y el sistema conserva el desacuerdo.
3. La priorización es explicable y sensible a incertidumbre.
4. PA puede recomendar wait, ask o abstain; no favorece actuar por defecto.
5. No se ejecuta ninguna acción externa sin permiso explícito y comprobable.
6. Datos prohibidos no aparecen en logs ni analítica.
7. Resultados y métricas son reproducibles sobre el mismo conjunto de prueba.
8. Los fallos de proveedores no interrumpen el funcionamiento central.

## 12. Estado y próximos hitos

- **Hito A — Especificación:** este documento define el contrato funcional inicial.
- **Hito B — Prototipo reproducible:** esquema de oportunidad, datos sintéticos, evaluador multicriterio y pruebas PA.
- **Hito C — Piloto controlado:** PYMEs del comercio, CSV autorizado, solo recomendaciones.
- **Hito D — Integraciones:** habilitar adaptadores uno por uno, en sandbox y con permisos mínimos.
- **Hito E — Operación:** activar acciones acotadas únicamente tras evidencia de seguridad, utilidad y autorización.

**Estado actual:** documento propuesto en rama de integración. No se afirma que el motor, los agentes, el MVP ni las integraciones estén operativos.
