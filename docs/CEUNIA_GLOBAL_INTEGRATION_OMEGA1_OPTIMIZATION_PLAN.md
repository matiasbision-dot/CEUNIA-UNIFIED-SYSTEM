# CEUNIA GLOBAL INTEGRATION Ω1
## Plan de optimización técnica, interoperabilidad y alianzas

**Estado:** propuesta ejecutable y backlog priorizado. No acredita conexiones externas, acuerdos comerciales ni despliegues.
**Base:** `main` en `28bd73f145303dc41dbf304e85c022a655b6c32a`.
**Principio:** CEUNIA conserva el gobierno de su núcleo; los proveedores son capacidades reemplazables.

## 1. Objetivo

Conectar de forma verificable el catálogo de proveedores, los adaptadores, MCP, INTER-IA, Punto Albedrío, CER y observabilidad. Evitar conectores duplicados, permisos cruzados y afirmaciones de integración no demostradas. Preparar demostraciones reproducibles para NVIDIA y otros socios.

## 2. Diagnóstico basado en la documentación de main

1. `INTEGRATION-READINESS-KERNEL.md` ya separa catálogo, credenciales presentes, autorización declarada, healthcheck y operación. Aclara que scopes declarados no equivalen a OAuth verificado y que SHA-256 no acredita autoría ni origen.
2. `CEUNIA_ECOSYSTEM_INTEGRATIONS_V1.md` define dominios distintos: `CEUNIA_PLATFORM`, `ONECLICK` y `ECOSYSTEM_PARTNERS`. Esta separación es obligatoria para cada conector.
3. `CEUNIA_REPOSITORY_CONSOLIDATION_AI_PARTNERS_2026-12-16.md` define adaptadores reemplazables, pruebas de conformidad y despliegue progresivo.
4. El README declara que contratos no equivalen a conexiones activas, pruebas locales no equivalen a producción y las demos sandbox no equivalen a transacciones reales.

## 3. Arquitectura objetivo

```text
Aplicaciones / Studio / ONECLICK
            |
       API Gateway
            |
 Identidad + Consentimiento + Políticas
            |
       INTER-IA Router
            |
   Punto Albedrío / Policy Gate
            |
   Provider Adapter Registry
       /      |       \
    MCP    APIs SDK   Local Runtime
       \      |       /
      Normalización de resultados
            |
       CER Event Ledger
            |
 Métricas / Tracing / Dashboard
```

Reglas:
- Un adaptador no decide sus propios permisos.
- MCP es una vía de exposición/consumo de herramientas, no sustituto de identidad, autorización, auditoría ni contrato de proveedor.
- INTER-IA enruta solo hacia capacidades registradas y habilitadas para el dominio solicitante.
- PA recomienda continuar, cambiar, esperar, pedir autorización o abstenerse; nunca concede permisos ni ejecuta por sí mismo.
- CER registra evidencia minimizada y referencias, no secretos ni prompts/datos sensibles por defecto.
- La selección de proveedor debe ser explicable y reproducible.

## 4. Contrato común mínimo

Cada adaptador deberá declarar:
- `provider_id`, `adapter_version`, `domain`, `environment`.
- `capabilities()`: modalidades, modelos/herramientas, límites y versiones declaradas.
- `healthcheck()`: comprobación sin efectos secundarios.
- `authorize()` / `revoke()`: scopes mínimos, consentimiento y revocación verificables.
- `invoke()`: petición tipada, timeout, presupuesto, idempotency key cuando corresponda.
- `normalize_response()`: salida común, referencia externa y estado.
- `normalize_usage()`: tokens/unidades, costo, latencia, límites y disponibilidad de métricas.
- `trace()`: correlation ID, request ID externo si existe y referencia CER.

Estados de readiness separados: `not_configured`, `credentials_present`, `authorization_verified`, `healthcheck_verified`, `sandbox_test_passed`, `production_verified`. No permitir que un estado superior se infiera de un booleano del caller. Cada transición requiere evidencia fechada, emisor autenticado, entorno, vigencia y método de verificación.

## 5. Prioridades

### P0: cerrar la arquitectura antes de sumar conectores
1. Crear un registro único de capacidades y proveedores, versionado y tipado.
2. Unificar contrato de adaptadores y eliminar diferencias de naming/semántica.
3. Vincular cada adaptador a dominio, producto, scopes, efectos externos y presupuesto.
4. Hacer que INTER-IA consulte el registro real y rechace capacidades no habilitadas.
5. Conectar cada decisión de routing y resultado con CER usando datos minimizados.
6. Añadir pruebas de contrato, permisos, fallos, timeouts, límites, idempotencia y revocación.

### P1: comparador multi-proveedor
1. Ejecutar una suite fija de tareas no sensibles con el mismo prompt/entrada, límites y criterio de scoring.
2. Medir calidad de tarea, latencia p50/p95, costo/unidad, errores, disponibilidad, cumplimiento de formato y necesidad de intervención.
3. Registrar modelo, versión, parámetros, fecha, región si está disponible, adaptador y versión de benchmark.
4. Separar mediciones reales, estimaciones de precio y mocks. No mezclar resultados.
5. Aplicar selección multiobjetivo: calidad mínima, presupuesto máximo, latencia objetivo y política del dominio. No elegir por precio aislado.

### P2: demo de socios
- NVIDIA: demostrar un flujo que pueda usar un endpoint NVIDIA NIM disponible en el entorno del usuario, con fallback explícito y comparación frente a al menos otro proveedor. Mantener el adaptador desacoplado del proveedor y registrar latencia, costo disponible, calidad y uso.
- OpenAI / Microsoft / Google / Anthropic / Hugging Face: adaptadores alternativos, pruebas equivalentes y gobernanza común.
- MCP Registry / Marketplace: empaquetar solo cuando existan instalación, documentación, seguridad, soporte, versionado y pruebas reproducibles.

## 6. Perfil NVIDIA: propuesta de valor comprobable

**Hipótesis de colaboración:** CEUNIA puede aportar una capa neutral de orquestación, evaluación comparativa, gobernanza, trazabilidad y supervisión humana para aplicaciones que consuman capacidades NVIDIA. NVIDIA puede aportar infraestructura acelerada, modelos/servicios y canales de ecosistema.

**Demostración mínima:**
1. Identificar endpoint/modelo NVIDIA realmente disponible y su modalidad de autenticación.
2. Ejecutar healthcheck sin efectos secundarios.
3. Ejecutar una suite pequeña de tareas sintéticas idénticas en NVIDIA y un segundo proveedor.
4. Medir latencia, errores, calidad y costo cuando el proveedor exponga datos suficientes.
5. Registrar CER sin credenciales, prompts sensibles ni datos personales.
6. Repetir la prueba con fallback y simular indisponibilidad.
7. Publicar resultados, entorno, límites y scripts reproducibles.

No afirmar alianza, aprobación, integración productiva ni rendimiento superior sin evidencia externa verificable.

## 7. Seguridad y gobierno

- Secretos solo en secret manager/entorno protegido; nunca en Git, logs, CER ni capturas.
- Scopes mínimos por dominio y por recurso; no compartir tokens entre CEUNIA_PLATFORM y ONECLICK.
- Webhooks: firma verificada, timestamp, nonce/replay protection, deduplicación e idempotencia.
- Límites de gasto, rate limits, timeout, circuit breaker y fallback explícito.
- Datos por defecto minimizados; prompts y respuestas completas desactivados en telemetría.
- Acciones con efectos externos requieren autorización humana explícita y registro.
- Dependencias con versiones fijadas, análisis de vulnerabilidades y licencias.
- Rollback documentado y kill switch por proveedor.
- Los resultados negativos y fallos se conservan en registros de aprendizaje restringidos; el reporte público resume sin filtrar información sensible.

## 8. Matriz de aceptación

| Gate | Evidencia requerida | No alcanza |
|---|---|---|
| G0 Contrato | Interfaz tipada y pruebas de conformidad | README o catálogo |
| G1 Configuración | Secreto presente en entorno seguro | Variable ficticia |
| G2 Autorización | OAuth/token validado y scopes mínimos | Scopes declarados |
| G3 Conectividad | Healthcheck firmado/atribuible y vigente | Mock o booleano |
| G4 Sandbox | Llamada real no productiva con resultado reproducible | Unit test con mock |
| G5 Evaluación | Benchmark comparable con métricas y versión | Una demo aislada |
| G6 Producción | Monitoreo, responsable, límites, rollback y aceptación humana | CI verde |
| G7 Partnership | Confirmación/documento del socio | Solicitud enviada o propuesta |

## 9. Backlog técnico y definición de terminado

- [ ] Auditar implementación actual de `ProviderAdapter`, `AdapterRegistry`, MCP y ranking INTER-IA.
- [ ] Mapear contratos duplicados y definir interfaz canónica con versionado semántico.
- [ ] Añadir registro declarativo de capacidades con esquema validado.
- [ ] Enforzar dominio y scopes en cada llamada.
- [ ] Conectar decisión de routing y resultado normalizado al ledger CER.
- [ ] Añadir pruebas de contrato y seguridad, incluyendo proveedor no autorizado, scopes insuficientes, timeout, respuesta inválida, duplicado, revocación y presupuesto agotado.
- [ ] Crear benchmark reproducible multi-proveedor con conjunto sintético versionado.
- [ ] Añadir workflow CI que ejecute lint, type checks, unit tests, contract tests y escaneo de dependencias.
- [ ] Crear demo NVIDIA solo después de disponer de endpoint y credenciales de sandbox autorizadas.
- [ ] Publicar matriz de madurez y limitaciones actualizada.

**Definition of Done:** todos los gates aplicables documentados; tests repetibles en CI; cero secretos; resultados separados por entorno; PR revisable; ninguna escritura a `main` desde esta rama.

## 10. Plan de ejecución

1. **Auditoría:** inspeccionar los módulos reales y los PR existentes; identificar solapamientos y dependencias.
2. **Contrato:** consolidar interfaz, registro y políticas.
3. **Integración interna:** conectar INTER-IA, MCP, PA y CER usando mocks solo para pruebas unitarias.
4. **Prueba sandbox:** habilitar proveedor real únicamente con credenciales y consentimiento explícitos.
5. **Benchmark:** comparar de forma justa y guardar evidencia.
6. **Partner package:** demo, arquitectura, benchmark, seguridad, documentación y propuesta de colaboración.
7. **Revisión:** abrir PR draft, ejecutar CI y solicitar revisión; no fusionar ni activar producción sin aprobación.

## 11. Indicadores de progreso

- Porcentaje de adaptadores que cumplen el contrato común.
- Porcentaje de llamadas con trazabilidad CER completa y minimizada.
- Cobertura de pruebas de contrato y políticas.
- Tasa de fallos/timeouts por proveedor.
- Calidad por tarea y latencia p50/p95.
- Costo por tarea completada, cuando exista medición real.
- Porcentaje de capacidades con autorización y healthcheck verificados.
- Tiempo de sustitución/fallback entre proveedores.
- Número de integraciones externas reproducibles y pilotos con usuarios.

Los objetivos numéricos se fijarán después de obtener la línea base; no inventar metas de rendimiento sin medición.

## 12. Límites explícitos

Este plan no demuestra que NVIDIA, OpenAI, Microsoft, Google, Anthropic u otro proveedor haya aceptado una alianza. Tampoco acredita que existan credenciales, endpoints productivos o pruebas de hardware. Una prueba sintética valida el software bajo condiciones definidas, no el rendimiento real de un proveedor ni una hipótesis científica. CEUNIA mantiene autonomía, privacidad, trazabilidad y control humano.
