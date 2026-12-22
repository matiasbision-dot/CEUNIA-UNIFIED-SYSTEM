# CEUNIA Evolution Runtime Ω1

**Estado:** implementación de referencia local; CI del head `41059aeeec9283008074ca5b49f4e22a3b296cd6` aprobado (9/9 workflows); revisión de seguridad y staging pendientes.  
**Propósito:** cerrar un primer circuito vertical entre INTER-IA, META-IA Router, Punto Albedrío, ejecución supervisada y Memoria Viva/CER.

## Flujo
1. Recibe una tarea y calcula su hash canónico. El contenido de la solicitud no se escribe en CER.
2. Consulta capacidades y estimaciones de proveedores registrados.
3. Aplica límites declarados de costo y latencia; estimaciones ausentes o inválidas excluyen al proveedor.
4. Produce una recomendación consultiva de Punto Albedrío: revisar un candidato o abstenerse.
5. No invoca proveedores durante la planificación.
6. Solo invoca el proveedor seleccionado después de comprobar aprobación explícita, acotada por principal, tarea, proveedor, scope y vencimiento.
7. Registra eventos append-only en SQLite mediante CEUNIA Ω12.
8. Devuelve resultado, hash de salida y estado.

## Componentes conectados
- Adaptadores: interfaz ProviderAdapter reemplazable.
- META-IA Router: selección determinista por costo estimado y luego latencia.
- Punto Albedrío: recomendación separada de autorización y ejecución.
- Memoria Viva / CER: eventos observados, evaluados, recomendados, autorizados y ejecutados.
- Ω12: persistencia SQLite y verificación de integridad de cadena.

## Uso mínimo
~~~python
from datetime import datetime, timedelta, timezone
from ceunia.evolution_runtime import EvolutionRuntime, EvolutionTask, HumanApproval
from ceunia.omega12_verifiable_memory import VerifiableMemory

memory = VerifiableMemory("ceunia_memory.sqlite3")
runtime = EvolutionRuntime(memory, adapters=[provider_adapter])
task = EvolutionTask(
    task_id="demo-001", capability="summarize",
    payload={"text": "Contenido autorizado"},
    requested_by="human-operator",
)
plan = runtime.plan(task)  # No invoca el proveedor.

# Después de revisión humana explícita:
approval = HumanApproval(
    approval_id="approval-001", principal="human-operator",
    task_id="demo-001", provider_id=plan.selected_provider,
    scope="provider:invoke",
    expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
)
result = runtime.execute(task, plan, approval)
print(result.status, result.output_sha256)
print(runtime.verify_evidence())
memory.close()
~~~

## Límites y controles
- Runtime de referencia local; no es un servicio desplegado ni una conexión MCP/A2A remota.
- El modo legado `HumanApproval` es un objeto local y no una credencial firmada; se conserva solo para demos/tests.
- El modo seguro `require_signed_approvals=True` exige un `SignedApprovalClaim`, un verificador Ed25519 confiable, emisor/controlador configurados y un `SQLiteApprovalReplayStore` persistente. Verifica la firma y los bindings exactos, consume durablemente `approval_id` + `task_id` y solo después solicita reserva de presupuesto al adaptador.
- La firma vincula el digest SHA-256 del sobre completo de la tarea: ID, capacidad, principal, scope, recurso, límites y payload. El digest de payload separado se conserva para trazabilidad.
- La configuración de registro de claves debe proceder de una fuente autenticada y administrada. La integración no resuelve por sí sola distribución autenticada, revocación inmediata entre instancias, KMS/HSM, cifrado/backup de SQLite ni aislamiento multi-tenant.
- Los adaptadores pueden tener efectos externos; solo deben registrarse adaptadores confiables y limitar sus capacidades. Los tests usan proveedores simulados.
- La memoria debe apuntar a un archivo SQLite persistente. Backups, cifrado, control de acceso, retención y anclaje externo siguen pendientes de despliegue.
- SHA-256 demuestra integridad del contenido registrado, no verdad, autoría ni fecha externa.
- CER conserva hashes y metadatos, no prompts ni respuestas completas.
- El ranking por costo y latencia es una política simple, no una evaluación de calidad del modelo.
- Las estimaciones solo sirven para selección. Antes de invocar, el runtime exige límites explícitos de costo y latencia y un adaptador que implemente `reserve()` + `invoke_reserved()`. La reserva debe devolver proveedor, ID, límites exactos, deadline y `hard_enforced=True`; cualquier ausencia o discrepancia bloquea la invocación.
- La declaración `hard_enforced=True` es un contrato del adaptador, no una prueba criptográfica de cumplimiento del proveedor. Cada adaptador real requiere certificación técnica específica, pruebas de cancelación/timeout y evidencia del proveedor.
- El runtime conserva una auditoría post-invocación y registra `COMPLETED_WITH_LIMIT_BREACH` si el uso real supera los límites declarados. Esa comprobación posterior detecta incumplimientos, no evita por sí sola un gasto ya realizado.

## Validación
~~~bash
python -m unittest tests.test_evolution_runtime tests.test_omega12_verifiable_memory -v
~~~
La adopción requiere CI, revisión de seguridad y conexión explícita de un adaptador real en entorno de prueba.
