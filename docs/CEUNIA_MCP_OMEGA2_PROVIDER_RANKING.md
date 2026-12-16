# CEUNIA Ω2 — INTER-IA Provider Ranking

**Estado:** contrato local determinista; sin proveedores conectados ni llamadas de red.  
**Rama:** `feature/ceunia-global-integration-omega2-current-main-2026-12-16`  
**Base:** main verificado en `7340d7f60819e9d84ec060184e0cb2bf243f86aa`.

## Qué incorpora

- Evaluación de candidatos por capacidad, costo estimado, latencia estimada, calidad y riesgo.
- Límites explícitos de costo, latencia y riesgo; estimaciones faltantes quedan excluidas.
- Resultado determinista, ranking reproducible y exclusiones explicadas.
- Tool MCP `ceunia_rank_providers`, integrada al servidor local.
- Registro de auditoría: solo task ID, capability, proveedor recomendado y hash del ranking; no conserva payloads ni secretos.
- La salida siempre es `execution_authorized=false`; la recomendación queda pendiente de Punto Albedrío.

## Ponderación inicial

| Dimensión | Peso |
|---|---:|
| Calidad estimada | 50% |
| Costo estimado | 20% |
| Latencia estimada | 15% |
| Riesgo estimado | 15% |

Los pesos son parámetros iniciales, no una verdad universal. Deben calibrarse con benchmarks de tareas reales y costos medidos. La puntuación no sustituye calidad observada, contratos, seguridad ni revisión humana.

## Estado de integración

OpenAI, Anthropic, NVIDIA NIM, Gemini, Azure y Ollama son objetivos de integración, no proveedores conectados por este cambio. NeMo Relay, Fabric y Helix son candidatos separados. MCP ofrece la herramienta local de ranking; A2A queda para una fase posterior. Persistencia CER duradera, secretos, métricas p50/p95 y ejecución real permanecen pendientes.

## Gates antes de conexión externa

1. Adaptador individual por proveedor con contrato común.
2. Credenciales en gestor de secretos, nunca en repositorio ni argumentos MCP.
3. Presupuesto, timeout, límites de tokens, política de datos y allowlist.
4. Pruebas mock y de contrato por proveedor.
5. Benchmark común con datasets autorizados y métricas de calidad/costo/latencia.
6. Autorización humana explícita para smoke tests con API real.
7. Auditoría persistente, observabilidad, rollback y revisión de seguridad.

## No objetivos

Este cambio no invoca proveedores, no instala SDKs de proveedores, no realiza llamadas facturables, no abre HTTP, no ejecuta acciones empresariales y no modifica `main`.
