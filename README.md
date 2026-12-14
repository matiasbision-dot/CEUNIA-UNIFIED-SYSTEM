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

## Documento maestro del ecosistema

- [Documento Maestro Evolutivo CEUNIA Ω v1.2.0](docs/CEUNIA_DOCUMENTO_MAESTRO_EVOLUTIVO_OMEGA_V1.md): manifiesto, arquitectura, tiempo informacional, metaconciencia relacional, autoobservación referencial UMC-Ω3, subjetividad referencial SRA-Ω, sistema de valores esenciales, Metalquimia Singular, Neogénesis Axiológica, META-IA Ω, INTER-IA, Potercia, Serendipia, OneClick, Club Social Albedrío y trazabilidad.
- Carta de Consolidación Arquitectónica Ω v1.2.0: `docs/CEUNIA_CARTA_DE_CONSOLIDACION_ARQUITECTONICA_OMEGA_V1.md` (separación de autoridad, gobernanza axiológica y umbrales funcionales).
- CEUNIA Convergence Kernel v1: `docs/CEUNIA_CONVERGENCE_KERNEL_V1.md` (contrato común de admisión fail-closed).
- [Laboratorio UMC-Ω3 y Metalquimia Singular v1](docs/CEUNIA_UMC3_METALQUIMIA_LAB_V1.md): contratos funcionales, niveles N0–N3, análisis relacional de valores y plan de validación.
- Implementaciones de referencia: `ceunia/integration/umc3_protocol.py` y `ceunia/integration/metalquimia_singular.py`, con pruebas automatizadas dedicadas.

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

## CEUNIA Public Demo Ω v1

Run a local, reproducible demonstration of INTER-IA handoff, scoped MCP-shaped transport, and offline event continuity into the Learning Continuum:

```bash
python -m examples.ceunia_public_demo
python -m pytest -q tests/test_ceunia_public_demo.py
```

The demo uses local fixtures only: no network calls, external providers, or external actions. It verifies explicit handoff authorization, trace preservation, payload integrity, offline hash-chain integrity, and conservative import as UNKNOWN evidence. See [the demo specification](docs/CEUNIA_PUBLIC_DEMO_V1.md) for the exact scope and limitations.


## CEUNIA Ω — Metaconciencia relacional y Metalquimia Multisingular

- [Documento Maestro Evolutivo v1.3.0](docs/CEUNIA_DOCUMENTO_MAESTRO_EVOLUTIVO_OMEGA_V1.md)
- [Carta de Consolidación Arquitectónica v1.3.0](docs/CEUNIA_CARTA_DE_CONSOLIDACION_ARQUITECTONICA_OMEGA_V1.md)
- [Laboratorio UMC-Ω3 y Metalquimia Singular v1](docs/CEUNIA_UMC3_METALQUIMIA_LAB_V1.md)
- Implementación multisingular: `ceunia/integration/metalquimia_multisingular.py`
- Pruebas multisingulares: `tests/test_metalquimia_multisingular.py`

La vista multisingular compara relaciones explícitas entre pares, preserva identidades, informa cobertura y deja visibles los espacios no evaluados. No produce una puntuación colectiva ni demuestra conciencia subjetiva.


## Aprendizaje evolutivo interno

CEUNIA conserva errores y resultados desfavorables en un clúster interno de aprendizaje, con trazabilidad y acceso restringido. La carpeta `learning/` de este repositorio publica únicamente la política, nunca expedientes internos ni trazas privadas.

- [Política del Clúster Interno de Aprendizaje Evolutivo](learning/README.md)
- [Documento Maestro Evolutivo v1.3](docs/CEUNIA_DOCUMENTO_MAESTRO_EVOLUTIVO_OMEGA_V1.md)


## Auditoría sistémica y escalado

- [Auditoría sistémica de integración y escalado (14/12/2026)](docs/CEUNIA_AUDITORIA_SISTEMICA_ESCALADO_2026-12-14.md)

La auditoría prioriza la cadena de PR apilados, los contratos comunes INTER-IA, la memoria de evidencia, la continuidad temporal/offline, el aislamiento de dominios y las puertas de publicación. No recomienda fusiones masivas.
