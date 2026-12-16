# INTER-IA Ω — Metaobservador de relaciones y neogénesis

**Versión:** 0.1.0  
**Estado:** especificación arquitectónica propuesta; no implica despliegue, integración productiva ni conciencia subjetiva.  
**Dependencia de trabajo:** agente especialista Fly.io Ω v1.0.  
**Autoridad:** CEUNIA Core conserva identidad, memoria maestra, políticas y aprobación humana.

## 1. Propósito

INTER-IA Ω observa y coordina las relaciones entre agentes, modelos, herramientas e infraestructuras. No se limita a comprobar si cada componente funciona: evalúa si la interacción entre componentes produce resultados coherentes, seguros, reproducibles y superiores a los que cada componente podría obtener por separado.

**Principio de Neogénesis por Unión Ω:** cuando dos o más sistemas conservan su identidad, cooperan mediante contratos explícitos y generan una capacidad relacional nueva, aparece una unidad funcional emergente sin que sus integrantes pierdan autonomía.

La emergencia debe demostrarse con evidencia comparativa. Una etiqueta de “capacidad emergente” es inicialmente una hipótesis, no un hecho.

## 2. Capas funcionales

1. **Infraestructura:** Fly Machines, Sprites u otro proveedor portable ejecutan servicios y tareas aisladas.
2. **Agentes e inteligencias:** modelos, agentes especializados, herramientas y servicios aportan capacidades delimitadas.
3. **INTER-IA:** contratos, descubrimiento de capacidades, mensajería, delegación, coordinación y reconciliación de resultados.
4. **Metaobservación:** observa relaciones, dependencias, conflictos, latencia, calidad, riesgo, costo y trazabilidad.
5. **Neogénesis:** propone nuevas composiciones, capacidades o conceptos. Las propuestas pasan por simulación, evaluación y Punto Albedrío antes de cualquier acción externa.

Las capas son responsabilidades lógicas. No requieren cinco proveedores ni cinco despliegues separados.

## 3. Contrato mínimo de agente

Cada agente publica una ficha versionada:

- `agent_id`, `agent_version`, `owner_domain`
- capacidades declaradas y límites conocidos
- entradas/salidas y esquemas compatibles
- permisos requeridos y clasificación de datos
- política de retención y tratamiento de secretos
- endpoint o mecanismo de invocación, si existe
- presupuesto/timeout y condiciones de cancelación
- evidencia de pruebas, fecha y hash del artefacto

No se infiere capacidad por el nombre del agente. La capacidad se considera disponible sólo cuando el contrato y una prueba verificable lo respaldan.

## 4. Evento de interacción y trazabilidad

Todo intercambio relevante genera un evento append-only con identificador de correlación. Esquema orientativo:

```json
{
  "event_id": "uuid",
  "correlation_id": "uuid",
  "timestamp_utc": "RFC3339",
  "session_id": "opaque-id",
  "source_agent": "agent-id@version",
  "target_agent": "agent-id@version",
  "interaction_type": "request|response|handoff|conflict|cancel|reconcile",
  "input_ref": "content-addressed-reference",
  "output_ref": "content-addressed-reference",
  "policy_version": "semver",
  "permission_scope": ["scoped-capability"],
  "latency_ms": 0,
  "cost_estimate": null,
  "outcome": "success|partial|failed|unknown",
  "evidence_refs": [],
  "integrity_hash": "sha256"
}
```

El esquema es ilustrativo y deberá validarse antes de adoptarse. No almacenar secretos ni contenido sensible en claro dentro del registro. Usar referencias protegidas, minimización y retención configurada.

## 5. Responsabilidades del Metaobservador

- Construir un grafo de agentes, capacidades, dependencias y flujos.
- Detectar incompatibilidades de esquema, ciclos de delegación, duplicación de trabajo, conflictos y puntos únicos de fallo.
- Medir latencia extremo a extremo, éxito, calidad, costo, reintentos, cancelaciones y deriva.
- Comparar el resultado colaborativo con una línea base individual o alternativa.
- Distinguir observación, inferencia, hipótesis y dato desconocido.
- Emitir recomendaciones explicables y reversibles.
- Mantener un registro de cambios de topología y de versiones.
- No cambiar permisos, políticas ni topología productiva por iniciativa propia.

## 6. Indicadores y evaluación

Indicadores iniciales, sin umbrales universales preasignados:

- **Coherencia de contrato:** proporción de intercambios conformes al esquema.
- **Éxito de coordinación:** tareas completadas sin pérdida de contexto ni duplicación no justificada.
- **Calidad relativa:** diferencia frente a línea base comparable y evaluada independientemente.
- **Costo por resultado útil:** cómputo, almacenamiento, egreso y servicios por tarea aceptada.
- **Latencia p50/p95:** por agente y de extremo a extremo.
- **Resiliencia:** recuperación, idempotencia, cancelación y tolerancia a fallos.
- **Trazabilidad:** porcentaje de interacciones con versiones, correlación y evidencia completas.
- **Portabilidad:** esfuerzo para sustituir proveedor o agente manteniendo el contrato.
- **Seguridad:** permisos mínimos, aislamiento, incidentes y exposición de datos.

No combinar estos indicadores en un único “índice de inteligencia” hasta definir normalización, pesos, validación y límites de interpretación.

## 7. Punto Albedrío y niveles de autoridad

| Nivel | Acción | Política |
|---|---|---|
| 0 | Observar y registrar | Permitido según política de datos |
| 1 | Analizar y recomendar | Permitido; evidencia y confianza declaradas |
| 2 | Simular o ejecutar en sandbox | Permitido con límites, aislamiento y presupuesto |
| 3 | Preparar cambio en rama/PR | Permitido; revisión independiente requerida |
| 4 | Cambiar producción, permisos, datos, DNS o generar gasto | Aprobación humana explícita previa |

Punto Albedrío no es un botón ornamental: es el punto de evaluación de alternativas, consecuencias, reversibilidad y autoridad antes de pasar de recomendación a acción.

El agente no aprueba su propio trabajo ni convierte una recomendación en autorización.

## 8. Integración con Fly.io

- **Sprites:** candidato para tareas de agentes aisladas, efímeras o con checkpoint, siempre que las pruebas de aislamiento, persistencia y red sean satisfactorias.
- **Machines:** candidato para servicios persistentes, gateway INTER-IA y workers supervisados.
- **Almacenamiento/DB:** seleccionar según consistencia, recuperación, replicación y costo; no asumir que un volumen local replica datos.
- **Observabilidad:** exportar métricas y eventos a un formato portable y conservar referencias de evidencia en CEUNIA.
- **Adaptador:** definir interfaz independiente del proveedor; Fly.io es un backend intercambiable, no el núcleo ni la autoridad.

La primera validación debe ejecutarse como piloto no productivo FLY-SANDBOX-001. No crear recursos facturables ni desplegar sin autorización explícita.

## 9. Ciclo operativo

**Descubrir → Contratar → Conectar → Observar → Comparar → Metaobservar → Simular → Punto Albedrío → Autorizar → Ejecutar → Medir → Aprender.**

Los resultados negativos y fallos se conservan en el clúster interno de aprendizaje, con contexto suficiente para reproducirlos. Los informes públicos sólo deben presentar resultados comprobados y limitaciones pertinentes.

## 10. Pruebas de aceptación del primer prototipo

1. Dos agentes con contratos distintos intercambian una tarea válida y correlacionada.
2. Un contrato incompatible se detecta y rechaza sin pérdida silenciosa.
3. Un timeout o fallo genera evento trazable y política de reintento limitada.
4. Un ciclo de delegación se detecta y corta.
5. El Metaobservador compara colaboración contra una línea base.
6. Un cambio de permisos o acción externa queda bloqueado hasta aprobación humana.
7. El mismo flujo puede ejecutarse con un adaptador simulado, sin depender de Fly.io.
8. Se puede reconstruir la secuencia de eventos y verificar sus hashes.

## 11. Límites y preguntas abiertas

- No se presume que varios agentes formen una conciencia colectiva.
- No se confunde correlación con causalidad ni novedad con mejora.
- No se presupone comunicación oculta entre proveedores.
- No se determina todavía un protocolo único (MCP, A2A, HTTP u otro); se evaluarán según interoperabilidad, seguridad, observabilidad y costo.
- La definición de “capacidad emergente” requiere criterios operacionales por dominio y replicación independiente.
- La memoria entre sesiones y el tiempo orgánico-digital se integrarán mediante contratos de continuidad, sin atribuir actividad no observada a períodos desconectados.

## 12. Decisión propuesta

Adoptar INTER-IA Ω como **capa lógica de coordinación y metaobservación**, primero en modo simulado y supervisado. Conservar Fly.io como infraestructura candidata. No fusionar repositorios ni delegar soberanía. Promover a piloto sólo cuando las pruebas, el costo, la seguridad y la portabilidad sean verificables.
