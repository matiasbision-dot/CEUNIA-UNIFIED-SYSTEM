# CEUNIA SYNERGY Ω
## Arquitectura transversal experimental MCP + A2A + trazabilidad

**Estado:** especificación y prototipo local experimental  
**Alcance:** transversal a los productos CEUNIA  
**Rama de trabajo:** `feature/ceunia-synergy-omega`  
**Límite:** no habilita integraciones productivas ni ejecución externa.

## 1. Objetivo

Construir una capa común de interoperabilidad para que los productos CEUNIA puedan descubrir herramientas, coordinar agentes y producir evidencia trazable, sin compartir indiscriminadamente memoria, datos personales o permisos.

La sinergia se considera demostrada únicamente cuando una integración reutilizable reduce duplicación o mejora una métrica verificable en más de un producto.

## 2. Estándares externos y responsabilidad CEUNIA

- **MCP (Model Context Protocol):** estándar para exponer herramientas, recursos y prompts entre aplicaciones de IA y sistemas externos. La versión de referencia consultada es la especificación publicada el 28-07-2026. CEUNIA define contratos locales y adaptadores; la conformidad real exige implementar y probar el transporte y los mensajes MCP oficiales.
- **A2A (Agent2Agent):** estándar de interoperabilidad entre agentes independientes. La versión de referencia consultada es 1.0.0. Incluye descubrimiento de capacidades, Agent Cards y gestión de tareas. El contrato local CEUNIA no se presenta como una implementación completa del protocolo.
- **Trazabilidad:** el prototipo incorpora identificadores de traza/span y una cadena SHA-256 de metadatos. No equivale por sí sola a OpenTelemetry, firma digital, no repudio ni almacenamiento inmutable.

Referencias oficiales:
- MCP: https://modelcontextprotocol.io/specification/2026-07-28
- A2A: https://a2a-protocol.org/v1.0.0/specification/
- A2A project: https://github.com/a2aproject/A2A

## 3. Planos de arquitectura

### Plano A. Núcleo de gobierno CEUNIA
Identidad del producto, políticas, permisos, Punto Albedrío, auditoría y criterios de evolución.

### Plano B. Interoperabilidad
- MCP: herramientas y recursos declarados mediante esquemas versionados.
- A2A: agentes identificables, capacidades publicadas y tareas con estados.
- Adaptadores: traducción entre contratos internos y formatos oficiales.

### Plano C. Observabilidad y evidencia
Cada operación relevante recibe `trace_id`; cada etapa, `span_id`; las etapas derivadas referencian `parent_span_id`. Los eventos conservan producto, actor, protocolo, instante y hash del contenido. El contenido sensible no se registra en el ledger.

### Plano D. Productos
ONECLICK, INTER-IA Ω, LIBÉLULA Ω, Club Social Albedrío, BIO-Ω, FIT, Go/Dots y MiDI ↔ VOZ Ω consumen la capa común mediante adaptadores y permisos propios.

## 4. Flujo de referencia

1. Un producto registra una intención explícita.
2. El orquestador identifica capacidades disponibles.
3. MCP expone herramientas permitidas; A2A identifica agentes y skills.
4. El sistema valida identidad, autorización, alcance, frescura y riesgo.
5. Punto Albedrío compara continuar, delegar, pedir confirmación, esperar, rechazar o escalar.
6. Las tareas se preparan con identificadores correlacionados.
7. Cada transición genera un evento de trazabilidad.
8. El resultado se evalúa contra baseline y se incorpora como evidencia, no como aprendizaje automático implícito.

## 5. Límites de seguridad

- Herramientas con escritura o efectos externos requieren aprobación explícita.
- Registrar una herramienta o agente no lo habilita para operar.
- Los agentes empiezan deshabilitados por defecto.
- Los agentes no comparten prompts internos, memoria privada ni credenciales por defecto.
- Ninguna decisión de Punto Albedrío autoriza por sí sola una compra, pago, reserva, publicación o cambio irreversible.
- Idempotencia, expiración, límites de tasa, autenticación, autorización y reconciliación son requisitos previos para conectores productivos.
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

## 7. Productos y adopción

La primera validación debe usar ONECLICK e INTER-IA Ω por la existencia de flujos y contratos experimentales. Después se reutiliza la capa en LIBÉLULA, Go/Dots, Club Social, BIO, FIT y VOZ. La incorporación requiere un adaptador, un contrato de producto y pruebas específicas. No se declara integración por mera documentación.

## 8. Estado de evidencia

- Contratos locales: prototipo.
- Registro de capacidades: prototipo local en memoria.
- Trazabilidad hash-linked: prototipo local en memoria.
- Transporte MCP real: no implementado.
- Transporte A2A real: no implementado.
- OpenTelemetry exporter: no implementado.
- Integraciones productivas: ninguna creada por este cambio.

**Criterio CEUNIA:** toda capacidad se etiqueta como concepto, especificación, prototipo, prueba controlada, validación externa u operación real.
