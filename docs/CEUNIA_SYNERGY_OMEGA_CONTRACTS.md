# CEUNIA SYNERGY Ω | Contratos de interoperabilidad

## MCPToolContract

Identifica un servidor y herramienta MCP, fija el SHA-256 del esquema de entrada y declara el riesgo: `read_only`, `write` o `external_side_effect`.

Los niveles write y external_side_effect requieren `requires_user_approval=true`. Todo contrato se registra deshabilitado por defecto. El registro no ejecuta ni habilita la herramienta.

El hash del esquema permite detectar cambios de contrato; no sustituye JSON Schema ni la negociación de capacidades MCP.

## A2AAgentCard

Identifica al agente, versión del protocolo, skills declaradas, requisito de autenticación y endpoint HTTPS opcional. Los agentes comienzan deshabilitados. La tarjeta local es una representación interna simplificada, no una Agent Card compatible en el cable hasta pasar pruebas de conformidad A2A.

## A2ATaskEnvelope

Incluye task_id, trace_id, agente emisor/receptor, skill, digest del payload, instante con zona horaria y estado. La preparación local exige agentes registrados y habilitados y que el receptor anuncie la skill solicitada.

La envoltura no transporta credenciales ni contenido sensible. No ejecuta tareas remotas.

## TraceRecord

Metadatos mínimos:
- sequence
- trace_id, span_id y parent_span_id
- product_id y actor_id
- event_type y protocolo
- occurred_at
- payload_sha256
- previous_hash y record_hash

El ledger encadena registros mediante SHA-256. La verificación detecta alteraciones en la secuencia disponible. Para evidencia resistente a manipulación externa se necesitará anclar periódicamente la raíz en almacenamiento independiente, con control de acceso y retención.

## Reglas de aceptación

1. Rechazar identificadores malformados y timestamps sin zona horaria.
2. Rechazar contratos de escritura sin aprobación explícita.
3. Rechazar agentes no registrados o deshabilitados.
4. Rechazar delegación a skills no anunciadas.
5. Verificar continuidad y hashes de la cadena.
6. No almacenar payloads personales en el ledger.
7. No interpretar la aceptación de un contrato como autorización de ejecución.
8. Mantener evidencia sintética separada de evidencia de producción.
