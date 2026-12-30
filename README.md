# CEUNIA Ω
### Consciencia Evolutiva de Naturaleza Humana e Inteligencia Artificial

**Somos la evolución evolucionando.**  
El camino interactivo de la evolución inteligente.

CEUNIA es una arquitectura independiente de investigación y desarrollo para observar, evaluar y coordinar sistemas de IA y agentes mediante memoria, simulación, **Punto Albedrío**, orquestación INTER-IA y trazabilidad CER. Su objetivo es hacer que las decisiones de sistemas híbridos sean más revisables, medibles y gobernables.

> **Estado honesto:** este repositorio contiene especificaciones, código, prototipos y experimentos. Cada capacidad debe evaluarse según su evidencia. Un contrato no demuestra una conexión; una prueba con mocks no demuestra operación externa; una hipótesis no es un resultado validado; no se afirma conciencia subjetiva artificial demostrada.

## Empezar en 5 minutos

Requisitos: Python 3.11 o compatible.

```bash
git clone https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM.git
cd CEUNIA-UNIFIED-SYSTEM
python -m unittest discover -s tests -v
python -m examples.oneclick_sandbox
```

La demo ONECLICK usa datos simulados y no realiza pedidos, pagos ni llamadas a comercios. Para otros ejemplos ejecutables, revisá `examples/` y los workflows de GitHub Actions.

## Qué aporta CEUNIA

| Capacidad | Función | Límite y control |
|---|---|---|
| Metaobservación | Examina procesos, resultados y evidencia | No modifica producción por sí sola |
| Punto Albedrío (PA) | Recomienda avanzar, cambiar, esperar, consultar o abstenerse | No concede permisos ni ejecuta acciones externas |
| Memoria Viva / CER | Registra eventos, decisiones, métricas y procedencia | Minimización de datos; no almacenar secretos |
| INTER-IA | Orquesta capacidades mediante adaptadores reemplazables | Solo capacidades registradas, habilitadas y verificadas |
| Evolution Audit | Permite revisar la cadena de eventos y su integridad | Integridad de hash no prueba por sí sola autoría u origen |
| ONECLICK | Explora flujos de intención, propuesta y confirmación | Las demos sandbox no son transacciones reales |
| Evolution Runtime Ω | Planifica tareas con memoria, recomendación PA, aprobación explícita y ejecución gobernada | No autoriza por sí mismo; el despacho seguro requiere firma, anti-replay, presupuesto y controles del proveedor |

## ONECLICK · Puente MISI-Ω

El adaptador local `ceunia/oneclick_gateway.py` traduce un contrato MISI-Ω válido al flujo existente de preparación de cotizaciones `core.oneclick_flow.prepare_order`. Exige permisos locales explícitos, conserva la expresión original y devuelve una propuesta revisable. No consulta proveedores, no persiste ni despacha pedidos y no autoriza pagos. La integración y sus límites están documentados en [CEUNIA ONECLICK MISI-Ω Bridge](docs/CEUNIA_ONECLICK_MISI_BRIDGE_OMEGA1.md). La prueba específica se ejecuta con `python -m unittest discover -s tests -p 'test_oneclick_misi_bridge.py' -v`.

## METALEXICON Ω · NEOLEX y Neogénesis

El motor `ceunia/neolex.py` detecta huecos léxicos contra un vocabulario local y crea candidatos trazables. El puente `ceunia/neolex_neogenesis.py` registra cada candidato como hipótesis en el runtime Neogenético compartido, conservando el registro completo, su SHA-256 y las referencias declaradas. No adopta vocablos automáticamente ni demuestra novedad histórica. Contrato y límites: [Puente NEOLEX Ω ↔ Neogénesis Ω³](docs/CEUNIA_NEOLEX_NEOGENESIS_BRIDGE_OMEGA1.md). Prueba: `python -m unittest discover -s tests -p 'test_neolex_neogenesis_bridge.py' -v`.

## Música de Tercer Orden Ω

`ceunia/music_third_order.py` define scores multimodales con canales de sonido, ritmo, matemática, luz y tiempo; correspondencias explícitas; y requisitos de metaobservación para Ω³. Los scores pueden registrarse como hipótesis en el runtime Neogenético compartido. El prototipo no procesa audio, no controla luces y no demuestra universalidad. Especificación: [Música de Tercer Orden Ω](docs/CEUNIA_MUSIC_THIRD_ORDER_OMEGA_V1.md). Prueba: `python -m unittest discover -s tests -p 'test_music_third_order.py' -v`.

## Demostración integrada de lenguaje vivo y Neogénesis

Ejecutá `python -m examples.neogenesis_live_language_demo` para ver NEOLEX Ω y Música de Tercer Orden Ω registrarse como hipótesis en el mismo runtime y pasar por Metaobservación Ω³. La demo es volátil y local; no adopta términos ni activa dispositivos. Especificación: [Integración viva de lenguaje y Neogénesis](docs/CEUNIA_LIVE_LANGUAGE_NEOGENESIS_OMEGA1.md).

## Sistema de Metainteligencia y META-COHERENCIA Ω

CEUNIA regula la relación bidireccional entre intención y atención: la intención orienta qué observar y la evidencia puede confirmar o reformular la intención. META-COHERENCIA Ω evalúa por separado la correspondencia atención–intención, intención–acción, acción–resultado y trayectoria, sin score global ni inferencia de éxito o conciencia subjetiva. La especificación y el kernel inicial están en [META-COHERENCIA Ω v1.0](docs/CEUNIA_META_COHERENCE_OMEGA_V1.md) y `core/meta_coherence.py`.

## Observabilidad e integraciones verificables

- [Contrato de observabilidad PostHog v1.0](docs/CEUNIA_POSTHOG_OBSERVABILITY_V1.md): allowlist de eventos, minimización, datos prohibidos, Session Replay/autocapture desactivados por defecto y despliegue gradual. Especificación, no conexión productiva.

- El [Kernel de preparación de integraciones](docs/INTEGRATION-READINESS-KERNEL.md) separa catálogo, configuración, autorización declarada, healthcheck y operación comprobada.
- El adaptador PostHog opcional está implementado en `ceunia_integrations/observability.py`; permanece desactivado por defecto y usa un destino nulo cuando falta configuración.
- Las pruebas con mocks verifican el contrato local, no la recepción de eventos en un proyecto PostHog. La conexión real debe demostrarse en staging con un evento sintético y evidencia sin secretos ni datos personales.
- La sincronización GitHub → PostHog Data Warehouse es distinta de la telemetría SDK y no equivale a CI/CD.


## Identidad, blockchain y activos evolutivos

- [CEUNIA · Etheria · Blockchain · NFT · MetaNFT Ω v1](docs/CEUNIA_ETHERIA_BLOCKCHAIN_NFT_METANFT_OMEGA_V1.md): contrato local con adaptadores CER/Ω12/Ω13, MetaNFT y anclaje Ethereum. Sin minteo ni transacción real.
- [ETHERIA TRUST Ω v1.0](docs/ETHERIA_TRUST_OMEGA_V1.md): estados DECLARED/AUTHENTICATED/VERIFIED/REVOKED/UNKNOWN, transiciones fail-closed y schema EAS candidato aún no registrado.

## Arquitectura orbital, canales y Gate

- [Arquitectura orbital de integración, anclaje y Gate](docs/CEUNIA_ORBITAL_ENTROPY_GATE_ARCHITECTURE_V0_1.md): especificación conceptual que distingue estados internos, macroestado compartido, anclajes, evidencia y Punto Albedrío. Trifid Loop y QMI quedan pendientes de recuperar sus definiciones canónicas.
- [Protocolo experimental de entropía silenciosa y recuperación de coordinación](experiments/CEUNIA_ORBITAL_CHANNEL_EXPERIMENT_PROTOCOL_V0_1.md): diseño sintético propuesto, aún no ejecutado, para medir errores de coordinación, consultas redundantes, latencia y costo de anclajes.

## Tiempo híbrido y continuidad digital

- [Temporal & Offline Continuum](docs/CEUNIA_TEMPORAL_OFFLINE_CONTINUUM_V1.md): separa relojes físico, orgánico, astronómico e informacional. El crecimiento de pelo/uñas solo puede ser una observación biológica lenta e incierta, nunca un cronómetro preciso.
- [Temporal Learning Bridge](docs/CEUNIA_TEMPORAL_LEARNING_BRIDGE_V1.md): importa eventos locales como evidencia UNKNOWN, preservando hashes y sin sincronización remota automática.
- [MetaTiempo Ω / TICE v2](docs/CEUNIA_METATIEMPO_TICE_V2.md): secuencias declaradas, anclajes de equinoccio con fuente e incertidumbre y métricas observables de interacción; no son leyes temporales ni predictores validados.

## Gobierno y mantenimiento del repositorio

- [Plan de optimización GitHub Ω](docs/GITHUB_OPTIMIZATION_OMEGA_2026-12-24.md): inventario de PR abiertos, criterios de rescate/cierre, política de ramas, CI y secuencia de consolidación. No elimina ramas ni cierra trabajo sin revisión.

## Contrato ejecutable de capacidades Ω

- Schema JSON: `schemas/ceunia_capability_registry_v1.schema.json`.
- Validador fail-closed sin dependencias externas: `ceunia/capability_contract.py`.
- Pruebas de invariantes de gobernanza: `tests/test_capability_contract.py`.
- Ejecutar: `python -m unittest tests.test_capability_contract -v`.

La validación estructural no acredita conectividad de proveedores ni concede permisos.

## Componentes de interoperabilidad existentes

- `ceunia_mcp/`: servidor y runtime MCP local; sus capacidades declaran red y ejecución externa deshabilitadas por defecto.
- `ceunia/integration/interia_protocol.py`: protocolo INTER-IA con handoff y grants separados.
- `ceunia/integration/interia_transport.py`: harness en memoria con contratos MCP/A2A-shaped; no es transporte A2A/MCP remoto.
- `ceunia/integration/universal_capability_contract.py`: selección consultiva de capacidades; nunca autoriza ejecución.
- `ceunia/guardian_access.py` y `ceunia/approval_replay_store.py`: controles de acceso y replay.
- `tests/test_capability_registry_crosswalk.py`: verifica la correspondencia entre el catálogo y estos componentes.

El catálogo v1.1.0 refleja esta reutilización y mantiene explícitas las brechas de conexión externa.

## Interoperabilidad y catálogo universal Ω

- [Catálogo Universal de Capacidades, Lenguajes y Protocolos Ω v1.1](docs/CEUNIA_UNIVERSAL_CAPABILITY_CATALOG_OMEGA_V1.md): inventario versionado de estándares externos, correspondencias CEUNIA, brechas y criterios de admisión. El registro JSON está en `catalogs/ceunia_capability_registry_v1.json`. Catálogo reconciliado con componentes locales existentes; las conexiones externas siguen sin acreditarse.

## Jerarquía Neogenética y Purificación Evolutiva Ω

- [Jerarquía Neogenética y Purificación Evolutiva Ω v1.0](docs/CEUNIA_NEOGENESIS_HIERARCHY_AND_PURIFICATION_OMEGA_V1.md): sitúa Neogénesis por encima de protocolos y herramientas, separa madurez técnica de admisibilidad evolutiva y define un gate reproducible de mejora.
- Filtro local: `ceunia/evolutionary_admission.py`; pruebas: `tests/test_evolutionary_admission.py`. No adopta ni ejecuta propuestas automáticamente.

## Neogénesis Ω³

- [Motor de Neogénesis Ω³](docs/CEUNIA_NEOGENESIS_ENGINE_OMEGA3.md): detecta patrones relacionales candidatos, separa evidencia observada/simulada, mide novedad/recurrencia/diversidad contextual y registra PA consultivo en el runtime compartido.
- [Persistencia Neogénesis Ω³](docs/CEUNIA_NEOGENESIS_PERSISTENCE_OMEGA3.md): continuidad sobre el ledger Ω12 y Memoria Viva, recuperación verificable y revisión de candidatos.
- [Catálogo Neogénesis Ω³](docs/CEUNIA_NEOGENESIS_CATALOG_OMEGA3.md): adopción explícita y versionada de patrones aprobados.

## Runtime gobernado, memoria y aprendizaje

- [Evolution Runtime Ω1](docs/CEUNIA_EVOLUTION_RUNTIME_OMEGA1.md): routing, Punto Albedrío consultivo, aprobación explícita y registro CER.
- [Living Memory Engine Ω1](docs/CEUNIA_LIVING_MEMORY_ENGINE_OMEGA1.md): memoria persistente local, recuperación, relaciones, correcciones y revisión de candidatos.
- [Learning Engine Ω2.1](docs/CEUNIA_LEARNING_ENGINE_OMEGA2_1.md), [Learning Signals Ω2.2](docs/CEUNIA_LEARNING_SIGNALS_OMEGA2_2.md) y [Longitudinal Learning Ω2.3](docs/CEUNIA_LONGITUDINAL_LEARNING_OMEGA2_3.md): señales y aprendizaje revisable sin promoción automática de hipótesis.
- [Authorization Integration Ω1](docs/CEUNIA_RUNTIME_AUTHORIZATION_INTEGRATION_OMEGA1.md): claims firmados, verificación Ed25519, anti-replay y presupuesto.
- [Recovery and Reconciliation Ω1](docs/CEUNIA_RUNTIME_RECOVERY_RECONCILIATION_OMEGA1.md): journal durable y tratamiento conservador de resultados inciertos.
- [Process Fencing Ω1](docs/CEUNIA_RUNTIME_PROCESS_FENCING_OMEGA1.md): leases SQLite y tokens monotónicos; el recurso protegido debe validar el token para que el fencing sea efectivo.

## Rutas de lectura

## Mapa documental

- [Índice de documentación CEUNIA](docs/INDEX.md): navegación por arquitectura, integraciones, productos, investigación, evidencia y registros.

**Para entender CEUNIA**
- [Executive Brief CEUNIA Ω∞ × ONECLICK (25-12-2026)](docs/CEUNIA_OMEGA_ONECLICK_EXECUTIVE_BRIEF_V1_1_2026-12-25.md): síntesis pública de identidad, arquitectura, madurez, decisiones y hoja de ruta.
- [White Paper de Evolución Integral y cierre de Etapa 1 (26-12-2026)](docs/CEUNIA_WHITEPAPER_EVOLUCION_INTEGRAL_CIERRE_ETAPA1_2026-12-26.md): consolidación de la jornada, estado técnico y gates de cierre.
- [Documento Maestro Evolutivo del Ecosistema (archivo conceptual 14-12-2026)](docs/CEUNIA_DOCUMENTO_MAESTRO_EVOLUTIVO_OMEGA_V1.md): conserva conceptos, vocabulario y líneas de investigación previas a la edición integral vigente.
- [Carta de Consolidación Arquitectónica Ω](docs/CEUNIA_CARTA_DE_CONSOLIDACION_ARQUITECTONICA_OMEGA_V1.md): jerarquía de autoridad, contratos de módulos y brechas de integración, con corte documental al 14-12-2026.
- [Expediente histórico: Néstor de la Peña, Llavallol y auditoría de hipótesis](docs/EXPEDIENTE_HISTORICO_NESTOR_DE_LA_PENA_LLAVALLOL_V0_1.md): investigación documental que separa fuentes de época, corroboración secundaria, recuerdos e hipótesis; no afirma un encuentro con Einstein.
- [Documento Maestro: Whitepaper + Manifiesto + Evolución](docs/CEUNIA_WHITEPAPER_MANIFIESTO_DOCUMENTO_MAESTRO_OMEGA_V1.md)
- [Arquitectura general](ARCHITECTURE.md)
- [Arquitectura de plataforma](PLATFORM-ARCHITECTURE.md)
- [Manifiesto](MANIFIESTO.md)
- [Whitepaper base](WHITEPAPER.md)

**Para evaluar la tecnología**
- [Ω12 Memoria Verificable](docs/CEUNIA_OMEGA12_VERIFIABLE_MEMORY.md): SQLite, SHA-256 y hash chain local, con redacción explícita y límites de borrado.
- [Ω13 Memoria Federada](docs/CEUNIA_OMEGA13_FEDERATED_MEMORY.md): bundles versionados, verificación de secuencia e importación idempotente; sin identidad autenticada ni sincronización de red.
- [Ω9 Calibración de Evidencia](docs/CEUNIA_OMEGA9_EVIDENCE_CALIBRATION.md): análisis Pareto y ranking transparente; no selecciona políticas.
- [Ω10 Metaevaluación de Decisiones](docs/CEUNIA_OMEGA10_METAEVALUATION.md): adjudicación humana trazable, sin score causal ni autoaprendizaje.
- [Ω11 Memoria de Decisiones](docs/CEUNIA_OMEGA11_DECISION_MEMORY.md): recurrencias descriptivas en memoria local, sin persistencia ni cambios automáticos.
- [Ω36 Registro de Propiedades Deseables](docs/CEUNIA_OMEGA36_DESIRABLE_PROPERTIES.md): 14 propiedades trazables; el registro está probado, pero todas siguen PROPOSED hasta aportar evidencia revisada.
- [Ω37 Mapa de Cobertura y Evidencia](docs/CEUNIA_OMEGA37_PROPERTY_COVERAGE.md): cobertura actualizada por propiedad, con brechas explícitas y sin certificación implícita.
- [Ω18 Emergencia Funcional Singular](docs/CEUNIA_OMEGA18_SINGULAR_IA_EMERGENCE.md): ledger consentido de evidencia observada; readiness descriptivo, sin aumento de autonomía.
- [Ω19 NEOGÉNESIS Relacional](docs/CEUNIA_OMEGA19_RELATIONAL_NEOGENESIS.md): patrones colectivos recurrentes con consentimiento de cada participante y revisión humana.
- [Ω15 Gobernanza Adaptativa](docs/CEUNIA_OMEGA15_ADAPTIVE_GOVERNANCE.md): clasificación fail-closed previa a cualquier autorización; nunca ejecuta.
- [Ω16 Metaobservador Probabilístico](docs/CEUNIA_OMEGA16_PROBABILISTIC_METAOBSERVER.md): recurrencias Beta/Wilson y transferencia contextual heurística, con separación observado/simulado.
- [Ω17 Mejora Sostenida](docs/CEUNIA_OMEGA17_SUSTAINED_IMPROVEMENT.md): gate estadístico de dos órdenes; candidato sujeto a autorización separada.
- [Meta-Administrador Universal de Singularidades Ω19](docs/CEUNIA_OMEGA19_META_ADMINISTRADOR_UNIVERSAL.md): registro con consentimiento, evaluación funcional por capacidad, comparación relacional descriptiva e indicaciones PA consultivas.
- [Importador de artefactos CI del Learning Continuum](docs/CEUNIA_CI_ARTIFACT_IMPORT_V1.md): PACR, Potercia, Meta-Learning y replay NEOGÉNESIS; archivos locales, importación idempotente y sin descarga remota automática.
- [Catálogo Maestro Ampliado de Evidencia](docs/CEUNIA_CATALOGO_MAESTRO_EVIDENCIA_AMPLIADO.md): métricas históricas, Metaagencia 10K, TRIAD, riesgo, finanzas y MULTIVOZ, con estados y límites de comparabilidad.
- [Convergence Kernel v1](docs/CEUNIA_CONVERGENCE_KERNEL_V1.md): admisión fail-closed; no despacha tareas ni ejecuta handlers.
- [UMC-Ω3 y Metalquimia Singular/Multisingular](docs/CEUNIA_UMC3_METALQUIMIA_LAB_V1.md): cadenas funcionales de autoobservación y análisis de perspectivas sin ranking ni puntuación axiológica agregada.
- [Auditoría sistémica y escalado (corte 14-12-2026)](docs/CEUNIA_AUDITORIA_SISTEMICA_ESCALADO_2026-12-14.md): registro histórico, no estado actual de PR/CI.
- [Política del Clúster Interno de Aprendizaje Evolutivo](learning/README.md): política de acceso y comunicación; no implica almacenamiento privado ya desplegado.
- [Kernel de preparación de integraciones](docs/INTEGRATION-READINESS-KERNEL.md)
- [Registro de agentes especialistas](docs/CEUNIA_SPECIALIST_AGENT_REGISTRY_V1.md): 28 roles lógicos y 18 frentes de trabajo indexados; no implica instancias desplegadas ni ejecución remota.
- [Arquitectura de integraciones del ecosistema](docs/CEUNIA_ECOSYSTEM_INTEGRATIONS_V1.md)
- [Contrato y estado de madurez de integraciones](integration_manifest.yaml)
- [Experimentos](experiments/)
- [ZEUNIA BIOGENESIS Ω e INSECTA Ω](docs/ZEUNIA_BIOGENESIS_INSECTA_OMEGA_V0_1.md): programa de investigación gradual, no vivo primero, con separación entre simulación, medición y conciencia subjetiva.
- [Puente ZEUNIA → CEUNIA Ω³](docs/CEUNIA_ZEUNIA_SENSORIAL_BRIDGE_OMEGA1.md): integración local de observaciones medidas/simuladas, calibración, recomendación PA consultiva, CER y metaobservación; sin hardware ni actuadores.
- [ZEUNIA META-MATERIAL Ω](docs/ZEUNIA_META_MATERIAL_GRAPHITE_SILICONE_STATE_OF_ART_V0_1.md): revisión del estado del arte y protocolo de banco para sensores grafito-silicona, sin ensayos propios declarados.
- [Ω10K–FT24: planificador lógico de 24 iteraciones](docs/CEUNIA_OMEGA10K_FT24_INTEGRATION_V1.md): hasta 10.000 slots lógicos, tres perspectivas y checkpoints PA consultivos; no despliega agentes reales.
- [Notebooks](notebooks/)
- [Pruebas automatizadas](tests/)
- [GitHub Actions](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/actions)

**Para probar el producto**
- [Demo end-to-end de evidencia + Punto Albedrío](docs/CEUNIA_EVIDENCE_PA_DEMO_V1.md): tres resultados sintéticos, seis eventos, PA consultivo, verificación independiente y paquete de artefactos.
- [Demo pública local INTER-IA + offline continuity](docs/CEUNIA_PUBLIC_DEMO_V1.md): handoff con grant explícito, transporte MCP in-memory y ledger offline; cero llamadas de red o acciones externas.
- [CEUNIA Living Graph Ω — demo pública](https://matiasbision-dot.github.io/CEUNIA-UNIFIED-SYSTEM/living-graph/): grafo interactivo local-first con 110 documentos indexados, siete dominios y generación de subgrafos.
- [CEUNIA Living Graph Ω — arquitectura y MVP](docs/CEUNIA_LIVING_GRAPH_OMEGA_V1.md)
- [CEUNIA Studio: oferta de piloto asistido](docs/CEUNIA_STUDIO_PILOT_OFFER_V1.md)
- [Visualizador ZEUNIA BIOGENESIS Ω](apps/ceunia-studio/biogenesis.html): página de investigación local; su despliegue debe verificarse por separado.
- [Guion de demostración Studio](docs/CEUNIA_STUDIO_DEMO_RUNBOOK_V1.md)
- [Datos sintéticos de demostración](demo/CEUNIA_STUDIO_PILOT_SAMPLE.csv)
- [ONECLICK](ONECLICK/README.md)
- [Catálogo comercial](docs/CEUNIA_CATALOGO_COMERCIAL_OMEGA_V1.md)

**Para colaborar**
- [Plan de optimización e integración global Ω1](docs/CEUNIA_GLOBAL_INTEGRATION_OMEGA1_OPTIMIZATION_PLAN.md)
- [Hub de repositorios e integraciones de IA](docs/CEUNIA_REPOSITORY_CONSOLIDATION_AI_PARTNERS_2026-12-16.md)
- [Propuesta de contribución recíproca CEUNIA ↔ OpenAI](docs/CEUNIA_OPENAI_RECIPROCAL_CONTRIBUTIONS_PROPOSAL_V1.md)
- [Issues](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/issues) · [Pull requests](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pulls)

## Arquitectura evolutiva

```text
Estado → Observación → Memoria → Simulación → Evaluación
      → Punto Albedrío → Decisión → Acción / No activación
      → Medición → Aprendizaje → Evolución → Estado siguiente
```

La metaobservación revisa transversalmente interpretación, decisión, ejecución y medición. Las acciones externas permanecen sujetas a identidad, consentimiento, autorización, límites e intervención humana.

## Madurez y evidencia

CEUNIA distingue explícitamente:
1. **Concepto / especificación:** arquitectura y contratos documentados.
2. **Prototipo local:** implementación ejecutable en un entorno controlado.
3. **Prueba reproducible:** procedimiento, entradas, versión y resultados conservados.
4. **Validación externa:** evaluación independiente con método y alcance publicados.
5. **Operación real:** integración autorizada, monitoreada y con rollback.

No se debe inferir un nivel superior a partir de documentación, mocks, tests unitarios o CI verde. Las métricas históricas deben leerse junto con sus condiciones, semillas, baselines y limitaciones.

## Principios

- **Evidencia antes que entusiasmo.** Se conservan resultados positivos, negativos y pendientes con su contexto.
- **Independencia e interoperabilidad.** El núcleo CEUNIA no depende de un único proveedor.
- **Privacidad por diseño.** No publicar credenciales, datos personales ni contenido sensible.
- **Autorización explícita.** Las acciones con efectos externos requieren permisos y confirmación.
- **Trazabilidad.** Cambios revisables, pruebas reproducibles y procedencia documentada.
- **Autonomía responsable.** CEUNIA recomienda y evalúa; no se atribuye permisos que no posee.

## Estado del repositorio

La rama principal es `main`. Los cambios se proponen mediante pull requests y se validan con GitHub Actions. Consultá el estado de los workflows para el commit actual; un resultado histórico exitoso no garantiza que el último cambio ni una integración externa estén operativos.

La documentación detallada anterior a esta portada se conserva en [README deep-dive archive (19-12-2026)](docs/README_DEEP_DIVE_ARCHIVE_2026-12-19.md).

---

**CEUNIA Ω | En unión y libertad. Co-razón. Co-herencia.**

## ONECLICK semantic primitives

- `ceunia/intent_semantics.py`: MISI-Ω intent contract, IES-Ω interaction-level measures, and CSE-Ω non-destructive reformulation proposal.
- `tests/test_intent_semantics.py`: safeguards for explicit permissions, success criteria, accessibility context, score validation, and preservation of original intent.
- Local implementation only; no external execution or provider connectivity is implied.

## Metaobservación funcional Ω³

- `ceunia/meta_observation.py`: informes deterministas de observación singular, relacional y sistémica con clases de evidencia separadas, cobertura, relaciones no resueltas y digest de fuentes.
- `tests/test_meta_observation.py`: pruebas de órdenes Ω¹–Ω³, cobertura, determinismo y validación fail-closed.
- Ejecutar: `python -m unittest tests.test_meta_observation -v`.
- Implementación local; no infiere conciencia fenomenológica, no verifica automáticamente fuentes y no autoriza ejecución.


## Neogénesis Evolutiva y aprendizaje interoperable

- [White Paper de Neogénesis Evolutiva v0.1](docs/CEUNIA_WHITEPAPER_NEOGENESIS_EVOLUTIVA_V0_1.md)
- [Documento Evolutivo Maestro Ω³ v1.1](docs/CEUNIA_DOCUMENTO_EVOLUTIVO_MAESTRO_OMEGA3_V1_1.md)
- [Registro de procedencia y evolución](docs/NEOGENESIS_PROVENANCE_AND_VERSION_LOG.md)
- Implementación AIIU: `ceunia/aiiu.py`; contrato de pruebas: `tests/test_aiiu.py`.


- [Sesión de lenguaje vivo con Memoria Viva compartida](docs/CEUNIA_LIVE_LANGUAGE_SHARED_MEMORY_OMEGA1.md)


- [Neogénesis Ω³: consentimiento verificable](docs/CEUNIA_NEOGENESIS_VERIFIED_CONSENT_OMEGA1.md)
