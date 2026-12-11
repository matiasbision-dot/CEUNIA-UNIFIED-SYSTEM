# CEUNIA SYNERGY Ω
## Arquitectura transversal experimental MCP + A2A + trazabilidad

**Estado:** especificación y prototipo local experimental  
**Alcance:** transversal a los productos CEUNIA  
**Rama:** `feature/ceunia-synergy-omega-mainline`  
**Límite:** no habilita integraciones productivas ni ejecución externa.

## 1. Objetivo

Construir una capa común de interoperabilidad para que los productos CEUNIA descubran herramientas, coordinen agentes y produzcan evidencia trazable, sin compartir indiscriminadamente memoria, datos personales o permisos.

La sinergia se demuestra únicamente cuando una integración reutilizable reduce duplicación o mejora una métrica verificable en más de un producto.

## 2. Estándares externos y responsabilidad CEUNIA

- **MCP (Model Context Protocol):** estándar para exponer herramientas, recursos y prompts entre aplicaciones de IA y sistemas externos. Versión de referencia consultada: especificación publicada el 28-07-2026. CEUNIA define contratos locales y adaptadores; la conformidad exige implementar y probar el transporte y los mensajes MCP oficiales.
- **A2A (Agent2Agent):** estándar de interoperabilidad entre agentes independientes. Versión de referencia consultada: 1.0.0. Incluye descubrimiento de capacidades, Agent Cards y gestión de tareas. El contrato local CEUNIA no es una implementación completa del protocolo.
- **Trazabilidad:** el prototipo incorpora identificadores trace/span y una cadena SHA-256 de metadatos. No equivale por sí sola a OpenTelemetry, firma digital, no repudio ni almacenamiento inmutable.

Referencias oficiales:
- MCP: https://modelcontextprotocol.io/specification/2026-07-28
- A2A: https://a2a-protocol.org/v1.0.0/specification/
- A2A project: https://github.com/a2aproject/A2A

## 3. Planos de arquitectura

### A. Gobierno CEUNIA
Identidad del producto, políticas, permisos, Punto Albedrío, auditoría y criterios de evolución.

### B. Interoperabilidad
- MCP: herramientas y recursos declarados mediante esquemas versionados.
- A2A: agentes identificables, capacidades publicadas y tareas con estados.
- Adaptadores: traducción entre contratos internos y formatos oficiales.

### C. Observabilidad y evidencia
Cada operación recibe `trace_id`; cada etapa, `span_id`; las etapas derivadas referencian `parent_span_id`. Los eventos conservan producto, actor, protocolo, instante y hash del contenido. El contenido sensible no se registra en el ledger.

### D. Productos
ONECLICK, INTER-IA Ω, LIBÉLULA Ω, Club Social Albedrío, BIO-Ω, FIT, Go/Dots y MiDI ↔ VOZ Ω consumen la capa común mediante adaptadores y permisos propios.

## 4. Flujo de referencia

1. El producto registra una intención explícita.
2. El orquestador identifica capacidades disponibles.
3. MCP expone herramientas permitidas; A2A identifica agentes y skills.
4. Se validan identidad, autorización, alcance, frescura y riesgo.
5. Punto Albedrío compara continuar, delegar, pedir confirmación, esperar, rechazar o escalar.
6. Las tareas se preparan con identificadores correlacionados.
7. Cada transición genera un evento trazable.
8. El resultado se evalúa contra baseline y se incorpora como evidencia, no como aprendizaje automático implícito.

## 5. Seguridad y límites

- Herramientas de escritura o con efectos externos requieren aprobación explícita.
- Registrar una herramienta o agente no lo habilita para operar.
- Los agentes empiezan deshabilitados por defecto.
- No se comparten prompts internos, memoria privada ni credenciales por defecto.
- Punto Albedrío no autoriza compras, pagos, reservas, publicaciones ni cambios irreversibles.
- Idempotencia, expiración, límites de tasa, autenticación, autorización y reconciliación son requisitos previos a conectores productivos.
- No se almacenan secretos ni payloads personales en los eventos de trazabilidad.

## 6. Despliegue por etapas

| Etapa | Entregable | Criterio de salida |
|---|---|---|
| 0 | Contratos y ledger local | Pruebas unitarias y verificación de cadena |
| 1 | Adaptador MCP de solo lectura | Pruebas de protocolo, autorización y errores |
| 2 | Adaptador A2A | Agent Card, negociación y ciclo de tarea interoperable |
| 3 | Exportación de trazas | Correlación entre producto, agente y herramienta |
| 4 | Piloto multi-producto | Métrica común mejorada en al menos dos productos |
| 5 | Revisión de producción | Seguridad, privacidad, operación y aprobación explícitas |

## 7. Adopción transversal

La primera validación debe usar ONECLICK e INTER-IA Ω por sus flujos experimentales. Después se reutiliza en LIBÉLULA, Go/Dots, Club Social, BIO, FIT y VOZ. Cada incorporación requiere adaptador, contrato de producto y pruebas. No se declara integración por mera documentación.

## 8. Estado de evidencia

- Contratos locales: prototipo.
- Registro de capacidades: prototipo local en memoria.
- Trazabilidad hash-linked: prototipo local en memoria.
- Transporte MCP real: no implementado.
- Transporte A2A real: no implementado.
- Exportador OpenTelemetry: no implementado.
- Integraciones productivas: ninguna creada por este cambio.

Toda capacidad se etiqueta como concepto, especificación, prototipo, prueba controlada, validación externa u operación real.


## 9. Preflight seguro y MCP Dual (ampliación experimental)

Se añade `core/synergy_preflight.py` como capa de política previa:

- `ProjectInspection` recibe únicamente rutas/indicadores declarados y rechaza rutas absolutas o traversal.
- `classify_project()` clasifica candidatos por nombres de archivos conocidos. No lee, importa ni ejecuta el proyecto.
- `LaunchPlan` fija los comandos propuestos y calcula un digest SHA-256.
- `evaluate_launch()` exige aprobación explícita ligada al digest exacto del plan. Si el plan cambia, la aprobación anterior no sirve.
- `MCPServerProfile` modela dos perfiles: `local_stdio` y `hosted_http`. Los perfiles locales declaran comando; los alojados exigen HTTPS. Ambos permanecen deshabilitados por defecto.
- `server_discovery_candidates()` solo filtra perfiles habilitados; no inicia procesos, abre sockets ni descubre servidores en la red.

**Límite importante:** `APPROVED` significa que la política local acepta el plan exacto; no ejecuta los comandos ni prueba que sean seguros. La ejecución requiere un runner separado, sandbox, autorización contextual, límites de recursos, registro y mecanismo de cancelación. El adaptador de transporte MCP real y sus pruebas oficiales de conformidad siguen pendientes.

La política reproduce el principio de seguridad observado en Fly.io: detección estática primero y comandos del proyecto solo después de aprobación explícita. No implica que CEUNIA use código de Fly.io.
