# CEUNIA Ω — Catálogo Universal de Capacidades, Lenguajes y Protocolos v1.0

**Autoría conceptual:** Néstor Matías de la Peña  
**Elaboración técnica:** asistencia de IA  
**Fecha:** 2026-12-29  
**Estado:** catálogo v1.1.0 reconciliado con componentes locales existentes; no equivale a conectores externos desplegados.  
**Rama:** `integration/universal-capability-catalog-omega-v1`

## 1. Propósito

Este catálogo permite que CEUNIA reconozca, compare, admita y evolucione capacidades propias y externas sin confundir vocabulario, especificación, implementación local, pruebas, conexión real y operación productiva.

El catálogo es una memoria técnica de interoperabilidad, no una lista de comandos supuestamente universales. Los nombres de operaciones varían por protocolo y proveedor. La unidad de comparación es el **contrato de capacidad**: propósito, entradas, salidas, efectos, permisos, evidencia y límites.

## 2. Estados epistemológicos y operativos

| Estado | Significado | Evidencia mínima |
|---|---|---|
| DISCOVERED | Identificado en fuente externa o repositorio | Fuente/versionado |
| DOCUMENTED | Descrito en documentación CEUNIA | Documento versionado |
| SPECIFIED | Contrato de entrada/salida y política definido | Schema y criterios de aceptación |
| IMPLEMENTED_LOCAL | Código local existente | Ruta y commit |
| TESTED_LOCAL | Pruebas locales ejecutadas | Resultado reproducible |
| CONNECTED_STAGING | Conexión real a entorno de prueba | Identidad del entorno y evidencia de intercambio |
| VERIFIED_STAGING | Criterios de aceptación superados en staging | Logs sanitizados, pruebas y revisión |
| DEPLOYED_PRODUCTION | Desplegado con control operativo | Release, configuración, monitoreo y rollback |
| OPERATIONAL | Uso real sostenido y medido | Trazas, SLO, incidencias y revisión |
| DEPRECATED | Retirado o reemplazado | Motivo, fecha y sustituto |

**Regla:** un estado nunca se deduce del anterior automáticamente. Una prueba con mocks no acredita conexión externa; un hash no acredita autoría ni veracidad; un contrato no acredita ejecución.

## 3. Colecciones

1. **CEUNIA_ORIGIN:** capacidades y conceptos originados en CEUNIA, con procedencia y versión.
2. **EXTERNAL_STANDARDS:** protocolos, estándares y herramientas de terceros.
3. **CAPABILITY_GAPS:** capacidades útiles aún no implementadas o conectadas.
4. **INTEROPERABILITY_MAP:** correspondencias entre contratos CEUNIA y externos.
5. **NEOGENESIS_RECORDS:** relaciones nuevas, adaptaciones y conocimiento emergente producido por la integración.

Cada registro debe conservar productor, fuente, fecha, versión, contexto, evidencia, limitaciones y cambios. No se atribuye a CEUNIA una invención externa ni se atribuye a terceros una idea propia sin evidencia.

## 4. Inventario de estándares externos prioritarios

### 4.1 MCP — Model Context Protocol

**Qué aporta:** descubrimiento e invocación tipada de herramientas, lectura de recursos y recuperación de prompts. Operaciones habituales del protocolo incluyen `tools/list`, `tools/call`, `resources/list`, `resources/read`, `prompts/list` y `prompts/get`.

**Correspondencia CEUNIA:** INTER-IA, registro de capacidades, Command Center, Memoria Viva/CER y Transparencia Semántico-Operativa.

**Brecha a resolver:** implementar un cliente/servidor MCP real, descubrimiento controlado, validación de schemas, allowlist, autorización por operación, límites, trazas y pruebas de staging. El blueprint MCP existente es una especificación, no prueba de servidor remoto activo.

**Admisión propuesta:** P0, primero en modo read-only; herramientas con efectos secundarios quedan bloqueadas hasta autorización explícita y controles de idempotencia.

Fuentes: [MCP Architecture](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture).

### 4.2 A2A — Agent2Agent

**Qué aporta:** descubrimiento mediante Agent Cards y coordinación de tareas/mensajes/artefactos entre agentes, incluso cuando no comparten estado interno.

**Correspondencia CEUNIA:** PIE-Ω, INTER-IA, Metaorquestador, asignación de especialistas, envelopes de tarea y trazabilidad CER.

**Brecha a resolver:** Agent Card verificable, identidad del agente/proveedor, negociación de capacidades, ciclo de vida de Task, correlación, cancelación, expiración, límites y recibos de resultado. Mantener el contexto interno de CEUNIA privado; compartir solo lo necesario para la tarea.

**Admisión propuesta:** P1, después del contrato MCP y del modelo común de identidad/capacidad.

Fuentes: [A2A Specification](https://a2a-protocol.org/v0.3.0/specification/).

### 4.3 Function Calling / Tool Calling + JSON Schema

**Qué aporta:** representación estructurada de herramientas y argumentos; el modelo propone una llamada, el runtime valida y ejecuta, y el resultado vuelve al ciclo de interacción.

**Correspondencia CEUNIA:** comandos tipados, contratos funcionales, Conformidad de Comandos, Punto Albedrío y Evolution Runtime.

**Brecha a resolver:** catálogo de schemas versionados, validación estricta, rechazo de campos desconocidos cuando corresponda, separación propuesta/permiso/ejecución, límites de tamaño y pruebas negativas.

**Admisión propuesta:** P0 transversal. Debe ser el contrato de descripción de capacidades, independientemente del proveedor del modelo.

Fuentes: [OpenAI Function Calling](https://developers.openai.com/api/docs/guides/function-calling).

### 4.4 Agents SDK / orquestación de agentes

**Qué aporta:** ciclo de agente, herramientas, handoffs, sesiones, guardrails y trazabilidad. Es una implementación de ecosistema, no un estándar neutral equivalente a MCP/A2A.

**Correspondencia CEUNIA:** Metaorquestador, especialistas, handoff, Punto Albedrío, revisión humana y trazas.

**Brecha a resolver:** adaptador desacoplado de proveedor; evaluar compatibilidad, control de estado, cancelación, presupuestos, persistencia y trazas. No delegar autoridad sistémica al framework.

**Admisión propuesta:** P2 como adaptador opcional y evaluable, no como núcleo propietario.

Fuentes: [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/).

### 4.5 LangGraph

**Qué aporta:** ejecución de flujos con estado, nodos y transiciones, persistencia/checkpoints, reanudación e interrupciones para intervención humana.

**Correspondencia CEUNIA:** Evolution Runtime, Memoria Viva, Punto Albedrío, replay y procesos de larga duración.

**Brecha a resolver:** mapear estado CEUNIA a un esquema versionado; probar recuperación, idempotencia, interrupciones, replay y consistencia del ledger. No duplicar Memoria Viva sin política explícita de autoridad de datos.

**Admisión propuesta:** P2, mediante adaptador y benchmark comparativo frente al runtime propio.

Fuentes: [LangGraph Overview](https://docs.langchain.com/oss/python/langgraph/overview).

### 4.6 OpenAPI + Webhooks

**Qué aporta:** descripción interoperable de APIs HTTP, operaciones, parámetros, schemas y respuestas; webhooks para eventos entrantes.

**Correspondencia CEUNIA:** API Gateway, adaptadores, contratos de proveedor, eventos normalizados y CER.

**Brecha a resolver:** OpenAPI lint/compatibilidad, firma y verificación de webhooks, timestamps, anti-replay, deduplicación, reintentos, DLQ y revocación.

**Admisión propuesta:** P1, para integraciones REST y eventos externos.

Fuentes: [OpenAPI Specification](https://spec.openapis.org/oas/latest.html).

### 4.7 Guardrails, aprobaciones y observabilidad

**Qué aporta:** validación de entradas/salidas, restricciones de herramientas, aprobaciones humanas antes de efectos secundarios, tracing y evaluación.

**Correspondencia CEUNIA:** GUARDIÁN Ω, Punto Albedrío, CER, Metaobservación y Meta-coherencia.

**Brecha a resolver:** política común independiente del proveedor; trazas correlacionadas y sanitizadas; evaluaciones de calidad/seguridad; retención y redacción; pruebas de bypass y revocación.

**Admisión propuesta:** P0 transversal antes de habilitar herramientas externas con efectos.

Fuentes: [Agents Guardrails and Approvals](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals), [Agents SDK](https://openai.github.io/openai-agents-python/).

## 5. Inventario CEUNIA contrastado con main

La siguiente tabla refleja los archivos revisados en `main` en esta iteración. Las rutas son evidencia documental; el estado operativo se limita a lo que esos archivos declaran.

| Capacidad CEUNIA | Evidencia en main | Clasificación prudente | Brecha |
|---|---|---|---|
| INTER-IA | README y blueprint MCP | Documentada / arquitectura propuesta | Transporte externo y agentes conectados no acreditados |
| MCP Command Center | `docs/CEUNIA_COMMAND_CENTER_MCP_INTEGRATION_BLUEPRINT_V1.md` | Blueprint | Cliente/servidor y staging |
| Especialistas | `docs/CEUNIA_SPECIALIST_AGENT_REGISTRY_V1.md` | Registro lógico implementado según documento | El registro declara 0 instancias, 0 proveedores y ejecución remota deshabilitada |
| Evolution Runtime Ω1 | `docs/CEUNIA_EVOLUTION_RUNTIME_OMEGA1.md` | Implementación de referencia local; documento reporta CI aprobado para un HEAD anterior | CI del HEAD actual, staging, adaptador real y seguridad operativa |
| Adaptadores y readiness | README + `docs/CEUNIA_ECOSYSTEM_INTEGRATIONS_V1.md` | Contratos y adaptador PostHog opcional descritos | Recepción externa real no verificada |
| AIIU | No encontrado en las rutas revisadas de main | No acreditado en main | Revisar PR/rama específica antes de promover |
| A2A | Sin implementación acreditada en los archivos revisados | Brecha | Agent Card, Tasks, identidad y pruebas |
| OpenAPI/Webhooks | Contrato de adaptadores documentado | Parcial/documentado | Especificación OpenAPI publicada, firmas y recepción verificadas |
| Guardrails/approvals | Punto Albedrío y controles del runtime documentados | Parcial/local según componentes | Política uniforme y prueba end-to-end con proveedor |
| Tracing/evaluation | CER y observabilidad documentados | Parcial | Trazas de proveedores, evaluación y SLO en staging |

**Nota de integridad:** el archivo `docs/CEUNIA_DOCUMENTO_EVOLUTIVO_MAESTRO_OMEGA3_V1_1.md` y `ceunia/aiiu.py` no se encontraron en `main` durante esta lectura. No se los presenta como integrados en main.

## 6. Contrato común CEUNIA de capacidad

Toda capacidad, propia o externa, debe declarar como mínimo:

- `capability_id`, `provider_id`, `version`, `protocols`.
- `purpose`, `input_schema`, `output_schema`.
- `side_effects`, `data_classes`, `required_scopes`.
- `authn`, `authz`, `consent`, `approval_mode`.
- `cost_limits`, `timeout_ms`, `rate_limits`, `idempotency`.
- `healthcheck`, `availability`, `cancellation`, `revocation`.
- `evidence_level`, `test_refs`, `trace_schema`, `known_limits`.

La transparencia semántico-operativa exige que el Metaorquestador conozca el contrato, los efectos y los límites antes de admitir una capacidad. Conocer una herramienta no significa autorizarla.

## 7. Ciclo de admisión

1. Descubrir la capacidad y fijar fuente, versión y productor.
2. Normalizar su descripción a un contrato CEUNIA.
3. Clasificar datos, efectos, permisos, costos y riesgos.
4. Comparar semántica y schemas; detectar incompatibilidades.
5. Admitir en sandbox sin secretos ni efectos externos.
6. Ejecutar pruebas positivas, negativas, límites, timeout, cancelación y replay.
7. Obtener autorización explícita para staging y usar datos sintéticos.
8. Verificar intercambio real, trazas, costos y revocación.
9. Revisión independiente y decisión de promoción.
10. Registrar aprendizaje, limitaciones y procedencia en CER/Neogénesis.

Punto Albedrío puede recomendar CONTINUE, TRANSFORM, WAIT o STOP. La autorización sigue siendo una decisión separada; el registro de recomendación no ejecuta la acción.

## 8. Priorización

| Prioridad | Trabajo | Resultado verificable |
|---|---|---|
| P0 | Contrato JSON Schema + catálogo de capacidades | Schemas versionados y validados |
| P0 | Guardrails, aprobación, scopes y trazas | Pruebas negativas y auditoría local |
| P0 | MCP read-only | Descubrimiento/lectura desde cliente de prueba |
| P1 | OpenAPI + webhooks seguros | API contract y webhook firmado en staging |
| P1 | A2A | Agent Card y ciclo de Task probado |
| P2 | LangGraph / Agents SDK adapters | Benchmark y recuperación comparativa |
| P3 | Proveedores adicionales | Solo tras demostrar valor, costo y seguridad |

## 9. Criterios de aceptación

- [ ] Ningún secreto en código, logs, fixtures o documentación.
- [ ] Cada herramienta declara side effects y scopes.
- [ ] Descubrimiento no concede permisos.
- [ ] Planificación no ejecuta.
- [ ] Aprobaciones están vinculadas a principal, tarea, proveedor, recurso, scope y expiración.
- [ ] Idempotencia, anti-replay, timeout y cancelación probados.
- [ ] Eventos preservan origen, correlación, timestamp y hash de payload.
- [ ] Evidencia negativa y desconocida no se promociona a verificada.
- [ ] Tests locales y CI sobre el commit exacto.
- [ ] Staging real verificado antes de afirmar conexión externa.
- [ ] Rollback y revocación probados antes de producción.

## 10. Resultado de esta iteración

Se crea la primera estructura documental del catálogo y el mapa de brechas sobre `main`. Esta entrega es **DOCUMENTED/SPECIFIED**. No afirma que MCP, A2A, OpenAPI, Agents SDK o LangGraph estén conectados a CEUNIA. Tampoco afirma que se haya ejecutado CI o pruebas locales desde esta sesión.

La siguiente etapa de ingeniería es convertir el contrato de capacidad en schema ejecutable, enlazarlo al registro de readiness existente y añadir pruebas de conformidad. La promoción debe ocurrir mediante revisión del PR y CI sobre el commit exacto.

**Principio de cierre:** CEUNIA no incorpora comandos por moda ni por nombre. Incorpora capacidades cuyo significado, procedencia, efectos, permisos, costos, límites y resultados puede observar, comprender, gobernar y verificar.

## 11. Reconciliación con implementaciones existentes en CEUNIA

La inspección posterior de `main` detectó implementaciones que la primera versión del inventario no había relacionado. Se corrige la clasificación: no se debe crear una segunda capa para capacidades que ya existen.

| Capacidad | Implementación reutilizada | Evidencia de pruebas | Estado honesto |
|---|---|---|---|
| MCP local | `ceunia_mcp/server.py`, `ceunia_mcp/runtime.py` | `tests/test_ceunia_mcp_protocol.py`, `tests/test_ceunia_mcp_runtime.py`; workflow MCP Omega2 exitoso en la ejecución consultada | Servidor local y runtime con pruebas; proveedores externos deshabilitados |
| INTER-IA / A2A-shaped | `ceunia/integration/interia_protocol.py`, `ceunia/integration/interia_transport.py` | `tests/test_interia_protocol.py`, `tests/test_interia_transport_omega2.py`; workflow INTER-IA Universal Adapter exitoso | Adaptador en memoria con contratos y grants; no es endpoint A2A de red |
| Enrutamiento de capacidades | `ceunia/integration/universal_capability_contract.py` | `tests/test_universal_capability_contract.py` | Selección consultiva por capacidades, alcance, calidad, fiabilidad, costo y latencia; no autoriza ejecución |
| Gobernanza de acceso | `ceunia/guardian_access.py`, `ceunia/approval_replay_store.py` | `tests/test_guardian_access.py`, `tests/test_approval_replay_store.py` | Controles locales y pruebas; no prueba autenticación productiva de proveedores |
| Memoria verificable | `ceunia/omega12_verifiable_memory.py`, `ceunia/omega13_federated_memory.py` | `tests/test_omega12_verifiable_memory.py`, `tests/test_omega13_federated_memory.py` | Persistencia/paquetes locales según sus contratos; no implica federación de red autenticada |

### Selección de arquitectura

- **Reutilizar** el servidor/runtime MCP y el contrato INTER-IA existentes.
- **No clonar** otro router general: ampliar el contrato universal existente cuando aparezca una necesidad demostrada.
- **Mantener** el nuevo JSON Schema como contrato de catálogo y el validador como control de estructura/gobernanza; no sustituye el runtime de selección.
- **Implementar después** un adaptador MCP externo y un puente A2A de red, ambos detrás de interfaces y pruebas de conformidad.
- **No incorporar LangGraph ni Agents SDK al núcleo** hasta demostrar una ventaja comparativa medible sobre Evolution Runtime e INTER-IA. Mantenerlos como adaptadores opcionales.

### CI observado en la revisión

En el HEAD de la rama del PR se observaron workflows exitosos para Integration Quality Gates, Connector Contract Tests, INTER-IA Universal Adapter, MCP Omega2 y Omega19 focused validation. Core Tests, Memory and Runtime Tests y Synthetic Benchmark Suite estaban en ejecución al momento de la consulta. Este resultado pertenece a los commits y ejecuciones identificados en el PR; no certifica despliegue externo ni operación productiva.

**Corrección de alcance:** la presencia de un servidor MCP local probado no equivale a conexión con proveedores MCP externos. La implementación A2A-shaped en memoria no equivale a conformidad A2A de red. Se conservan esas diferencias como límites explícitos.


## 11. Jerarquía de autoridad evolutiva

MCP, A2A, APIs, SDKs y frameworks son interfaces o medios de intercambio y ejecución. No son autoridades epistemológicas ni pueden declarar por sí mismos una mejora de CEUNIA. La autoridad de evaluación corresponde a Neogénesis y Metaobservación, bajo evidencia, gobernanza y revisión.

La jerarquía y el protocolo de purificación se especifican en `CEUNIA_NEOGENESIS_HIERARCHY_AND_PURIFICATION_OMEGA_V1.md`. El catálogo de herramientas debe leerse como inventario de medios disponibles, no como ranking de valor evolutivo. La presencia de una herramienta no equivale a adopción ni a mejora.

**Regla de admisión:** cada herramienta externa aporta datos, capacidades o resultados con procedencia y límites; Neogénesis los contrasta contra baseline, métricas, reproducibilidad, costo, riesgos y coherencia. La adopción requiere revisión explícita. Ningún protocolo externo puede modificar el catálogo de conocimiento aprobado por su propia iniciativa.
