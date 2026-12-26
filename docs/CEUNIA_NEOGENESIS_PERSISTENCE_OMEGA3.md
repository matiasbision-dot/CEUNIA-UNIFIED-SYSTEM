# CEUNIA Ω³ — Persistencia y continuidad del Motor de Neogénesis

**Estado:** segunda iteración de integración, pendiente de CI y revisión.  
**Componentes:** `neogenesis_runtime.py`, `neogenesis_engine.py`, `neogenesis_persistence.py`.  
**Persistencia:** `LivingMemoryEngine` + `VerifiableMemory` (ledger Ω12 existente).

## Decisión arquitectónica

El motor no crea otra base de datos ni otra memoria paralela. En modo persistente utiliza la misma instancia de `LivingMemoryEngine` y el mismo ledger SQLite/Ω12 que puede compartir `EvolutionRuntime`.

La continuidad se implementa mediante un event sink opcional en `NeogenesisRuntime`. El evento se escribe primero en el ledger y solo después se incorpora a la cadena en memoria. Si la escritura durable falla, el evento no se añade al runtime.

## Uso integrado

```python
from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.neogenesis_engine import NeogenesisEngine
from ceunia.learning_continuum import LearningContinuum

ledger = VerifiableMemory("ceunia.sqlite3")
memory = LivingMemoryEngine(ledger)

neogenesis = NeogenesisEngine(memory_engine=memory)
learning = LearningContinuum(runtime=neogenesis.runtime)

# Los eventos de LearningContinuum se escriben en el mismo ledger
# porque comparten el runtime con event sink persistente.
```

`EvolutionRuntime` puede recibir la misma instancia `memory` para compartir la capa Ω12. El runtime MVP `CEUNIAEngine` conserva por ahora su almacén local de metadatos; el puente tipado con ese entrypoint queda como siguiente integración.

## Persistencia y recuperación

- Cada evento del runtime se guarda como `NEOGENESIS_RUNTIME_EVENT`, con secuencia, contenido, referencias, hashes y esquema versionado.
- La clave del evento es determinista respecto del identificador de evento; repetir una escritura idéntica es idempotente.
- Al iniciar, el adaptador verifica primero la integridad del ledger.
- Después reconstruye la cadena de eventos en orden y comprueba que los hashes recalculados coincidan.
- Comprueba secuencias contiguas, ausencia de duplicados y concordancia entre runtime existente y ledger.
- Si detecta corrupción, redacción de un evento necesario o discrepancia, falla cerrado y no reconstruye un estado parcial.

Las observaciones persistidas conservan la clave de patrón, tipo de relación, contexto, resultado, procedencia y referencia de evidencia. Los identificadores directos de entidades no se guardan en el payload compartido.

## Candidatos en Memoria Viva

Los candidatos que superan los umbrales se guardan como `learning_candidate` con estado `candidate` en la misma Memoria Viva. El registro incluye:

- Clave de patrón.
- Perfil multidimensional de evaluación.
- Identificador de la evaluación que lo originó.
- Referencias de evidencia.
- `promotion_authorized = false`.
- `execution_status = not_executed`.

La revisión se registra mediante `NeogenesisEngine.review_candidate(...)`, que delega en el mecanismo de revisión de `LivingMemoryEngine`. Aprobar un candidato no ejecuta acciones ni modifica automáticamente el catálogo de referencia del motor.

## Integración de eventos

El event sink se instala en el objeto `NeogenesisRuntime` compartido. Por ello, `LearningContinuum` puede escribir evaluaciones y checkpoints PA en el mismo historial persistente sin una segunda integración de eventos.

La capa `EvolutionRuntime` comparte el ledger Ω12 mediante `LivingMemoryEngine`; sus decisiones, reservas y resultados mantienen sus propios tipos de evento. El enlace entre ambos dominios se realiza por referencias de evidencia y memoria, no por fusión de identidades.

## Límites todavía abiertos

1. Catálogo de referencia versionado y adopción explícita de patrones aprobados.
2. Revocación de consentimiento y ciclo de vida de autorizaciones.
3. Relaciones con solapamiento parcial y evolución temporal de entidades.
4. Puente tipado con el runtime MVP `CEUNIAEngine`.
5. Concurrencia multi-proceso, locking y recuperación ante fallos entre varios escritores.
6. Política de redacción para eventos del motor y reconstrucción parcial controlada.
7. Cifrado, ACL, backups, restauración y hardening de despliegue.
8. Pruebas de carga, fault injection y revisión de seguridad independiente.

## Criterios de aceptación de esta iteración

- Reiniciar el proceso reconstruye la misma secuencia y el mismo head hash.
- Una escritura idéntica no duplica eventos.
- Un error del ledger impide el append en memoria.
- La corrupción del payload impide el replay.
- Los eventos de LearningContinuum compartidos quedan persistidos.
- Los candidatos aparecen en Memoria Viva como no aprobados y pueden revisarse.
- No se persisten identificadores directos de entidades.
- CI completo pasa sobre el HEAD exacto.

**Resultado buscado:** continuidad real entre sesiones, una sola genealogía persistente para el runtime neogenético y una conexión directa con Memoria Viva, sin convertir candidatos en capacidades aprobadas por defecto.
