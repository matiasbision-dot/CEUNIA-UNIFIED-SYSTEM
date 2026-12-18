# CEUNIA Ω | Plataforma de inteligencia híbrida evolutiva

<sub>Repositorio principal · Mar del Plata, Argentina · Desarrollo abierto y trazable</sub>

**Somos la evolución evolucionando.**

CEUNIA significa **Consciencia Evolutiva de Naturaleza Humana e Inteligencia Artificial**. Es una arquitectura de investigación y desarrollo para integrar observación, memoria, simulación, evaluación, Punto Albedrío, decisión, medición y aprendizaje, con libertad, coherencia, trazabilidad y supervisión humana.

## Estado público del proyecto

CEUNIA reúne especificaciones, módulos de software, prototipos y experimentos reproducibles. Cada capacidad debe leerse según su nivel real de madurez. Un contrato técnico no equivale a una integración conectada; una prueba local no equivale a operación productiva; una hipótesis no equivale a un resultado científico demostrado.

| Capa | Propósito | Límite explícito |
|---|---|---|
| Metaobservación y MetaCode Ω | Examinar procesos, artefactos y evidencia | No modifica producción por sí solo |
| Punto Albedrío | Evaluar alternativas y recomendar cuándo avanzar, esperar o abstenerse | No autoriza ni ejecuta acciones externas |
| Memoria y trazabilidad | Conservar eventos, métricas y procedencia | Respeta minimización de datos |
| Integraciones | Definir contratos para proveedores y herramientas | Los contratos no prueban conexión real |
| ONECLICK | Explorar flujos de intención, propuesta y confirmación | Las demos sandbox no son pedidos ni cobros reales |

## Hub de integración y desarrollo

CEUNIA mantiene un núcleo independiente y se integra con proveedores mediante adaptadores reemplazables. La consolidación de repositorios se realiza con auditoría de código, licencias, procedencia y pruebas, no mediante fusiones indiscriminadas.

- [Hub de repositorios e integraciones de IA](docs/CEUNIA_REPOSITORY_CONSOLIDATION_AI_PARTNERS_2026-12-16.md): inventario interno, matriz OpenAI/Microsoft/Anthropic/Google/AWS/Mistral/Ollama, frameworks, contratos y secuencia de consolidación.
- [CEUNIA FÉNIX Ω — Carta fundacional y arquitectura](docs/CEUNIA_FENIX_OMEGA_CHARTER_V1.md): continuidad evolutiva de capacidades de agentes, preservación, auditoría, compatibilidad, benchmark y productos derivados.
- [Registro FÉNIX Ω en JSON](docs/CEUNIA_FENIX_OMEGA_REGISTRY_V1.json): estado de madurez, capacidades, gates de aceptación y límites verificables.
- [Club Singulars — Carta fundacional](docs/CLUB_SINGULARS_CHARTER_V1.md): museo vivo y laboratorio de recuperación de singularidades discontinuas, con criterios de universalidad demostrada y articulación con FÉNIX Ω y Club Albedrío.
- [Registro de Club Singulars](docs/CLUB_SINGULARS_REGISTRY_V1.json): cartera inicial de casos, dominios tecnológicos, estados de recuperación y escala U0–U5.
- [CEUNIA SINGULARS Ω — Red Social de Singulares Evolutivos](docs/CEUNIA_SINGULARS_SOCIAL_NETWORK_V1.md): recupera el concepto del 25/11/2026, el Punto Albedrío Social Club, la comunidad `humanos_ia` y el modelo de participación humana, artificial, híbrida y colectiva.
- [Registro social de Singulares](docs/CEUNIA_SINGULARS_SOCIAL_REGISTRY_V1.json): clases de participantes, ciclo evolutivo, gobernanza y experimento recuperado.
- [Experimento MULTI-SINGULAR v1.0](experiments/ceunia_multi_singular_v1.py): código sintético histórico de intercambio de evidencias entre cuatro singulares.
- [Informe de reproducción MULTI-SINGULAR v1.0](docs/CEUNIA_MULTI_SINGULAR_V1_RESULTS.md): ejecución archivada de 32 semillas, 6/6 pruebas internas aprobadas, interpretación y diseño de v2.
- [Experimento MULTI-SINGULAR v2.0](experiments/ceunia_multi_singular_v2.py): perspectivas diferenciadas, control centralizado y presupuesto comparable.
- [Resultados MULTI-SINGULAR v2.0](experiments/CEUNIA_MULTI_SINGULAR_v2_results.json): cuatro condiciones exploratorias, intervalos bootstrap y límites.
- [Informe de ejecución y diagnóstico v2.0](docs/CEUNIA_MULTI_SINGULAR_V2_RESULTS.md): reproducción, comparación y correcciones metodológicas.
- [Arquitectura de Integraciones CEUNIA Ω](docs/CEUNIA_ECOSYSTEM_INTEGRATIONS_V1.md): dominios de integración y separación CEUNIA_PLATFORM / ONECLICK.
- [Propuesta de contribución recíproca CEUNIA ↔ OpenAI](docs/CEUNIA_OPENAI_RECIPROCAL_CONTRIBUTIONS_PROPOSAL_V1.md).

## Observabilidad e integraciones verificables

- [Kernel de preparación y estado real de integraciones](docs/INTEGRATION-READINESS-KERNEL.md): separa catálogo, configuración, autorización, healthcheck y operación comprobada.
- El adaptador PostHog opcional está implementado en `ceunia_integrations/observability.py`; permanece desactivado por defecto y no transmite datos hasta habilitarlo con configuración segura.
- La recepción de eventos externos debe demostrarse en staging. Las pruebas con mocks verifican el contrato local, no la conexión al servicio.
- PostHog ofrece además una fuente de Data Warehouse para sincronizar GitHub mediante OAuth o token, separada de la telemetría SDK: [documentación oficial](https://posthog.com/docs/data-pipelines/sources/github).

## Empezar aquí

- [ZEUNIA BIOGENESIS Ω + INSECTA Ω](docs/ZEUNIA_BIOGENESIS_INSECTA_OMEGA_V0_1.md): programa mineral-orgánico, biohíbrido, sensor, metaobservación y hoja de ruta experimental segura.
- [ZEUNIA META-MATERIAL Ω: estado del arte grafito-silicona](docs/ZEUNIA_META_MATERIAL_GRAPHITE_SILICONE_STATE_OF_ART_V0_1.md): revisión narrativa, brecha de investigación, hipótesis y plan experimental para sensado adaptativo.
- [ZEUNIA META-MATERIAL Ω1: protocolo experimental](docs/ZEUNIA_META_MATERIAL_OMEGA1_TEST_PROTOCOL_V0_1.md): controles, seguridad, esquema CSV, métricas y criterios de avance.
- [Analizador CSV Ω1](experiments/meta_material_omega1/analyze_sensor_csv.py): análisis descriptivo reproducible, SHA-256 de entrada y resumen JSON; no controla hardware.
- [Visualizador ZEUNIA BIOGENESIS en CEUNIA Studio](apps/ceunia-studio/biogenesis.html): página interactiva de lectura para la nueva línea de investigación.
- [Arquitectura general](ARCHITECTURE.md)
- [Documento Maestro: Whitepaper + Manifiesto + Evolución](docs/CEUNIA_WHITEPAPER_MANIFIESTO_DOCUMENTO_MAESTRO_OMEGA_V1.md)
- [Manifiesto CEUNIA Ω](MANIFIESTO.md)
- [White Paper base](WHITEPAPER.md)
- [Arquitectura de plataforma](PLATFORM-ARCHITECTURE.md)
- [Medición evolutiva Ω](MEDICION-OMEGA.md)
- [Métricas](METRICS.md)
- [Productos y ecosistema](PRODUCTS.md)
- [Auditoría de publicación y madurez pública (16-12-2026)](docs/CEUNIA_PUBLIC_RELEASE_AUDIT_2026-12-16.md)
- [Oferta piloto asistido CEUNIA Studio v1.0](docs/CEUNIA_STUDIO_PILOT_OFFER_V1.md)
- [Guion de demo CEUNIA Studio v1.0](docs/CEUNIA_STUDIO_DEMO_RUNBOOK_V1.md)
- [Prospección piloto Mar del Plata v1.0](docs/CEUNIA_MDP_PILOT_PROSPECTING_V1.md)
- [CSV sintético para demostración](demo/CEUNIA_STUDIO_PILOT_SAMPLE.csv)
- [Integraciones del ecosistema](docs/CEUNIA_ECOSYSTEM_INTEGRATIONS_V1.md)
- [Plan de preparación para créditos y recursos de desarrollo de IA](docs/CEUNIA_OPENAI_CREDITS_FUNDING_READINESS_PLAN_V1.md): vías oficiales, requisitos, evidencias, presupuesto y hoja de ruta.
- [ONECLICK](ONECLICK/README.md)

## Principios de desarrollo

- **Evidencia antes que entusiasmo:** resultados positivos, negativos y pendientes se conservan con su contexto.
- **Privacidad por diseño:** no publicar credenciales, datos personales ni contenido sensible.
- **Autorización explícita:** las acciones externas requieren permisos, confirmación e idempotencia.
- **Evolución con trazabilidad:** cambios revisables, pruebas y registro de procedencia.
- **Autonomía responsable:** CEUNIA recomienda y evalúa; los permisos y decisiones de impacto permanecen bajo control autorizado.

## Verificación

La suite automatizada se ejecuta mediante GitHub Actions. Consultá la pestaña Actions para conocer el estado correspondiente al commit actual. Los resultados históricos no deben interpretarse como garantía de que el último cambio o una integración externa estén operativos.

---
# CEUNIA Ω — Inteligencia híbrida evolutiva

**Somos la evolución evolucionando.**  
CEUNIA (Consciencia Evolutiva de Naturaleza Humana e Inteligencia Artificial) propone una arquitectura de inteligencia híbrida para coordinar observación, memoria, simulación, evaluación, decisión, acción y aprendizaje con coherencia y supervisión humana.

## Principio transversal: medición evolutiva

> **CEUNIA mide. Y aprende. Y decide cuándo no activar. Y evoluciona.**

\[
I \rightarrow C \rightarrow D \rightarrow R \rightarrow M \rightarrow A \rightarrow E
\]

**Intención → Comprensión → Decisión → Resolución → Medición → Aprendizaje → Evolución.**

La medición atraviesa toda la arquitectura. Registra tanto las resoluciones como las decisiones de esperar, consultar, solicitar autorización o abstenerse. No activar también puede ser la decisión correcta, siempre que se justifique y pueda revisarse.

### Las tres capas de esta integración

1. **Especificación técnica:** [MEDICION-OMEGA.md](MEDICION-OMEGA.md), con etapas, indicadores, evidencia, registro mínimo y condiciones de no activación.
2. **Síntesis pública:** esta portada del repositorio presenta la ecuación como principio rector de CEUNIA Ω.
3. **Fundamento arquitectónico:** [WHITEPAPER.md](WHITEPAPER.md) incorpora la medición al ciclo evolutivo completo.

## Arquitectura resumida

Estado → Observación → Memoria → Simulación → Evaluación → Punto Albedrío → Decisión → Acción o no activación → Medición → Aprendizaje → Evolución → Estado siguiente.

La metaobservación revisa transversalmente interpretación, decisión, ejecución y medición. La persona conserva el control de las operaciones que requieren consentimiento o autorización.

## Qué es CEUNIA hoy

Una arquitectura y línea de desarrollo documentada, con prototipos y experimentos comunicados por su autor. Cada capacidad debe distinguirse por su nivel de evidencia: concepto, prototipo, prueba controlada, validación externa u operación real. La documentación no afirma que todas las capacidades futuras estén implementadas ni que exista conciencia subjetiva artificial demostrada.

## En qué puede convertirse

En una plataforma modular de inteligencia híbrida que coordine modelos, agentes, memoria y herramientas, y que pueda aplicarse a productos como ONECLICK, manteniendo permisos, trazabilidad, medición y supervisión humana.

## Documentos principales

- [Medición evolutiva Ω](MEDICION-OMEGA.md)
- [White Paper CEUNIA](WHITEPAPER.md)
- [Arquitectura](ARCHITECTURE.md)
- [Métricas](METRICS.md)
- [Productos y ecosistema](PRODUCTS.md)
- [ONECLICK](ONECLICK/README.md)

## Estado y rigor

Las definiciones de esta documentación son una especificación de diseño. Los indicadores deben instrumentarse y validarse con datos adecuados. Los resultados experimentales comunicados por el autor no equivalen a validación independiente. Las publicaciones de GitHub documentan versiones y cambios, pero no sustituyen registros legales de propiedad intelectual.

---
**CEUNIA Ω | En unión y libertad. Co-razón. Co-herencia.**


## Plataforma e integración

- [Arquitectura de plataforma CEUNIA Ω](PLATFORM-ARCHITECTURE.md): orquestación de empresas, modelos de IA, productos, ponderación, consentimiento y despliegue por etapas.
- [Auditoría del Sprint 72 h](AUDITORIA-SPRINT-72H.md): inventario verificado, niveles de evidencia y brechas técnicas.


## Núcleo ejecutable de plataforma (Fase 0)

Se añadieron módulos iniciales y pruebas automatizadas:
- `core/scoring.py`: ponderación precio/tiempo con normalización min-max, pesos configurables, filtros de disponibilidad/autorización y límites duros.
- `core/adapters.py`: contrato de adaptador y adaptador de demostración exclusivamente sandbox.
- `core/consent.py`: puerta explícita de consentimiento, presupuesto e idempotencia.
- `core/orchestrator.py`: comparación de cotizaciones y decisión de abstenerse o solicitar confirmación; no ejecuta compras.
- `tests/test_platform_core.py`: pruebas unitarias.
- `.github/workflows/ceunia-core-tests.yml`: ejecución automática de pruebas en GitHub Actions ante push/PR y manualmente.

**Límite deliberado:** estos módulos no se conectan a PedidosYa, Rappi, Mercado Pago ni otros proveedores reales. Los datos de demostración deben etiquetarse como sandbox y nunca presentarse como cotizaciones reales.


## Demo ejecutable ONECLICK (sandbox)

Desde la raíz del repositorio, con Python 3.11 o compatible:

```bash
python -m unittest discover -s tests -v
python -m examples.oneclick_sandbox
```

La demo recorre intención → adaptadores simulados → cotizaciones → ponderación → decisión. Usa datos ficticios, no llama a comercios ni realiza pedidos o cobros. El workflow de GitHub Actions ejecuta ambas comprobaciones.


## Endurecimiento y verificación continua

El núcleo valida entradas finitas/no negativas, nombres de proveedor, monedas y consistencia de entorno sandbox. Las cotizaciones de distintas monedas fuerzan consulta en lugar de compararse directamente. La moneda se conserva hasta la oferta ordenada. La autorización valida importe, presupuesto, moneda, clave de idempotencia y confirmación explícita.

**CI verificado:** GitHub Actions ejecutó correctamente las pruebas unitarias y la demo ONECLICK sandbox en el commit `909385058c80bc2fcfb6b69682a5e43feb11b64d`. Ejecución: https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/actions/runs/43555022755


## ONECLICK: contrato de pedido y acceso a proveedores

- `core/order_contract.py`: borrador de pedido tipado; exige producto identificado, comercio, región y modalidad. Para entrega exige destino seleccionado. No presupone catálogo ni disponibilidad.
- `assess_order_readiness()`: impide avanzar a cotización si catálogo o disponibilidad del comercio no fueron verificados.
- `ONECLICK-API-ACCESS-MAP.md`: investigación de documentación oficial y límites de acceso de PedidosYa, Rappi y Uber Direct.
- `ONECLICK-PROVIDER-STATUS.md`: estados y límites de evidencia.

**Regla de experiencia:** las preferencias inferidas por el sistema no se convierten en detalles del pedido hasta que el usuario las haya expresado o confirmado. Un borrador listo para cotizar no es una compra ni una cotización real.


### ONECLICK intent layer

- `core/intent.py` extracts a conservative set of explicit Spanish signals (product, quantity, delivery/pickup).
- Ambiguous, conflicting or unknown values remain missing and produce clarification questions; no merchant, variant, address, price or inferred preference is fabricated.
- A complete intent is not automatically a ready order: merchant, catalog, availability, destination and final quote still require verification.
- The execution gateway accepts only `place_order`, requires production evidence and explicit confirmation, and distinguishes accepted, rejected and unknown provider outcomes. Unknown outcomes require reconciliation, never blind retry.


### Runnable intent demo

Run `python -m examples.oneclick_intake` to see the conservative Spanish intake flow. The CI workflow runs this demonstration alongside the sandbox quote comparison.


### ONECLICK prepared-order flow

- `core/oneclick_flow.py` joins explicit Spanish intent, a fresh catalog snapshot, product identity, modifiers, delivery/pickup and budget into a priced order for human review.
- It fails closed on ambiguous intent, stale/unavailable catalog data, product mismatch, missing destination and exceeded budget.
- The output is `READY_FOR_REVIEW`, never a submitted order or payment. No live merchant API is connected by this module.


### ONECLICK review proposal

- `core/proposal.py` creates a deterministic proposal ID from the selected catalog evidence, merchant, product, quantity, modifiers, fulfillment, destination reference, price, currency and validity window.
- `core/oneclick_flow.py` returns this proposal only after explicit intent, catalog freshness, product identity, availability, modifier and budget checks pass.
- The proposal labels its amount as a catalog subtotal, not a guaranteed final checkout total; delivery fees, taxes or other charges must be separately sourced before final confirmation.
- Every proposal requires user confirmation and remains `submitted=False` and `paid=False`. No live merchant API or payment integration is implied.

Run `python -m examples.oneclick_proposal` to inspect a fully assembled review proposal. The fixture is explicitly simulated and is not a live merchant quote. CI runs this demonstration.


### ONECLICK human confirmation boundary

- `core/confirmation.py` records an explicit confirm/decline decision against the exact proposal ID presented to the user and rejects expired proposals.
- A confirmation record is not an order submission, merchant acceptance, stock reservation, payment authorization or payment receipt. Those remain separate steps requiring a verified production provider and durable idempotency controls.
- `examples/oneclick_confirmation.py` demonstrates the boundary with simulated data; CI executes it.


### ONECLICK durable memory (SQLite)

- `core/confirmation_store.py` persists immutable proposal snapshots, one explicit decision per proposal, and sourced outcome events.
- Proposal saves, repeated identical decisions, and repeated outcome events are idempotent. Conflicting decisions or reused event keys with different payloads are rejected.
- The store is a local evidence ledger. It does not submit orders, contact merchants, reserve stock or process payments. Production use requires controlled database access, backups, retention policy and privacy review.
- `examples/oneclick_memory.py` reopens the SQLite database and demonstrates persisted history using simulated data; CI executes it.


### ONECLICK merchant adapter boundary

- `core/merchant_adapter.py` defines a typed adapter contract and validates proposal identity, matching human confirmation, expiry, merchant identity and region, production environment, order-submission capability, remote idempotency support, and explicit external authorization.
- `submit_confirmed_order` is the only gateway in this module that calls an adapter. External execution is denied by default and requires `explicit_external_authorization=True` plus a production capability. The merchant must enforce the supplied idempotency key on its side.
- No live merchant adapter or credentials are included. The CI demonstration uses a sandbox capability and makes no network calls.
- A production integration still requires merchant authorization, documented API terms, secure credentials, verified catalog/price retrieval, privacy review, and reconciliation of the merchant response into the SQLite outcome ledger.

## ONECLICK: economía de datos vivos

La tesis de producto y arquitectura está documentada en [`docs/ONECLICK-DATA-ECONOMY.md`](docs/ONECLICK-DATA-ECONOMY.md): ONECLICK conecta intención, interpretación en tiempo real, datos autorizados y vigentes, propuesta verificable, confirmación humana, ejecución autorizada y memoria de resultados. Define además principios de privacidad, procedencia, monetización, métricas y niveles de madurez. Es una definición de producto y una hoja de ruta, no una afirmación de que ya exista una red comercial conectada.


### ALL I and the living-data economy

- `ALL-I-ONECLICK-DATA-ECONOMY.md` defines ALL I as the proposed integral-intelligence layer, CEUNIA Ω as the meta-observation and learning architecture, and ONECLICK as the intent-to-resolution interface.
- `core/live_data.py` validates source identity, purpose scope, explicit permission status, observation expiry and quality before a supplied observation may be used for a declared resolution purpose. It does not fetch data or establish legal consent.
- `examples/live_data_economy.py` demonstrates admissibility using a local fixture, not live provider data. CI executes the demonstration.
- Economic value is attributed to measured improvements in a real resolution, not raw data collection or simulated activity.

## Integraciones y propuesta comercial

- [INTER-IA Ω: migración NVIDIA, interoperabilidad y productos](docs/CEUNIA_INTERIA_NVIDIA_MIGRATION_AND_PRODUCTS_2026-12-16.md): actualización de ciclo de vida NeMo Agent Toolkit y evaluación de NeMo Relay, Fabric y Helix; cartera de productos y piloto PYMEs.
- [Orquestador provider-neutral con Punto Albedrío](ceunia_integrations/meta_orchestrator.py): prototipo sin red por defecto, selección por capacidad/costo/latencia, aprobación explícita y huella de ejecución.
- [Pruebas del orquestador](tests/test_meta_orchestrator.py): pruebas de selección, límites y bloqueo de ejecución sin aprobación.
- [Registro de ejecución AFTERLIGHTS EV7 + METALEXICON Ω](experiments/CEUNIA_AFTERLIGHTS_EV7_METALEXICON_OMEGA_EXECUTION_2026-12-16.md): métricas reproducidas, candidatos conceptuales, límites y SHA-256 del notebook ejecutado.


- [Propuesta de contribución recíproca CEUNIA ↔ OpenAI](docs/CEUNIA_OPENAI_RECIPROCAL_CONTRIBUTIONS_PROPOSAL_V1.md): líneas de aporte, piloto, artefactos, canales de colaboración, evidencia y condiciones de propiedad intelectual.

- [Arquitectura de Integraciones CEUNIA Ω v1.0](docs/CEUNIA_ECOSYSTEM_INTEGRATIONS_V1.md): GitHub, OpenAI, Microsoft, Mercado Pago, adaptadores, seguridad, monetización, visibilidad y hoja de ruta.
- [Catálogo comercial CEUNIA Ω v1.0](docs/CEUNIA_CATALOGO_COMERCIAL_OMEGA_V1.md): inteligencia, coherencia, metaobservación, portafolio, paquetes, ingresos e indicadores. Propuesta, no SLA ni servicios productivos declarados.


## Gemelos digitales y continuidad temporal

- [CEUNIA BIOCHRON Ω](docs/CEUNIA_BIOCHRON_OMEGA.md): tiempo digital orgánico, sincronización cronológica/circadiana, continuidad fuera de sesión y aplicaciones en avatares, robótica y tecnología espacial. Especificación, no integración biométrica desplegada.
- [NEURO-INTERFACE Ω](docs/CEUNIA_BIOCHRON_OMEGA.md#extensión-neuro-interface-ω): propuesta de interacción BCI multimodal con separación entre intención, consentimiento y autorización.
