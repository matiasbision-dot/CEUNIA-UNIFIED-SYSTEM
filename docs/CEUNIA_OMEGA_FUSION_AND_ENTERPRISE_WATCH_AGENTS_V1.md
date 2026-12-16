# CEUNIA Ω | Fusion & Enterprise Watch Agents v1.0

**Estado:** framework inicial implementado; no equivale a agentes desplegados 24/7 ni a conexiones externas activas.

## Familias de agentes

### Repository Fusion Agents
- Inventarian repositorios, ramas, commits, cambios, dependencias, pruebas y evidencia.
- Comparan objetivos y fuentes; detectan duplicaciones, divergencias y dependencias.
- Generan propuestas de convergencia y listas de verificación.
- No fusionan, publican, borran ni modifican repositorios automáticamente.
- Exigen revisión humana, CI y evidencia de compatibilidad antes de recomendar integración.

### Enterprise Watch Agents
Se crea un agente individual por empresa, con foco, fuentes oficiales y cadencia independiente. El registro inicial incluye OpenAI, Microsoft, Google, Anthropic, NVIDIA, AWS, GitHub, PostHog, Mercado Pago, Salesforce, Apple y DeepSeek.

Cada agente debe observar modelos, APIs, SDK, agentes y protocolos; cambios de producto, versiones, precios y límites; programas de desarrolladores, startups y partners; créditos, convocatorias, marketplaces; incidentes, deprecaciones, seguridad y términos; y oportunidades concretas para CEUNIA.

## Tiempo sincrónico TICE

SynchronizedClock es el punto de integración con TICE. Acepta un proveedor de tiempo inyectado que devuelve una fecha con zona horaria o un SynchronizedInstant con secuencia. Cuando no hay proveedor TICE conectado, informa explícitamente UTC_FALLBACK; nunca simula sincronización TICE.

Se localizaron las ramas TICE feature/ceunia-metatiempo-tice-v2-scalable, integration/ceunia-metatiempo-tice-v1b y integration/ceunia-metatiempo-tice-v1. La rama v2 contiene generación y alineación de secuencias, anclas astronómicas con timestamp y métricas de ventanas temporales. Sin embargo, el módulo inspeccionado no expone una función de reloj actual sincronizado (now), ni contrato de deriva/consenso/offline. Por eso el adaptador de reloj permanece inyectable y declara UTC_FALLBACK hasta definir y verificar esa interfaz. La integración con las ramas TICE debe hacerse mediante una PR coordinada, no copiando código a ciegas.

## Memoria y trazabilidad

AgentLedger usa SQLite para registrar eventos con agente, tipo, hash, instante, origen del reloj y metadatos. Deduplica por agente y hash. No almacena por diseño el contenido completo de documentos externos ni credenciales.

## Operación continua

El despliegue requiere runner persistente o GitHub Actions programado, conectores de lectura a fuentes oficiales, cola de observaciones, deduplicación, clasificación, registro CER/ledger, informes, alertas, healthchecks, reintentos y límites de tasa. La cadencia de los perfiles es un objetivo, no una garantía. Un cron no es un proceso siempre activo. El modo 24/7 requiere infraestructura ejecutora y credenciales autorizadas.

## Gobernanza

- Punto Albedrío antes de cualquier efecto externo.
- Propuestas de fusión nunca equivalen a autorización de merge.
- Lectura por defecto; escrituras y publicaciones requieren aprobación.
- Separación entre CEUNIA, OneClick y socios.
- Hallazgos negativos conservados en el clúster interno de aprendizaje.
- Distinguir hecho, inferencia, hipótesis y oportunidad.
- Los agentes no pueden registrarse como socios ni solicitar acceso en nombre del usuario sin aprobación.

## Pruebas

python -m unittest tests.test_enterprise_watch_agents -v

La suite valida contratos locales, reloj inyectado, fallback explícito, cadencias, hash, deduplicación y ausencia de auto-merge. No valida feeds, credenciales, disponibilidad externa ni operación 24/7.
