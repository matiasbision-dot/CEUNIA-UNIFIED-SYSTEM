# CEUNIA Ω³ · Sesión de lenguaje vivo con Memoria Viva compartida

## Propósito

La demostración NEOLEX + Música de Tercer Orden + Neogénesis + Metaobservación puede ejecutarse ahora en dos modos:

- **Volátil:** modo predeterminado, sin persistencia entre procesos.
- **Persistente:** recibe una instancia existente de `LivingMemoryEngine` y conecta el runtime mediante `NeogenesisLedgerAdapter` al ledger Ω12 compartido.

No se crea una base de datos paralela. El propietario de la aplicación conserva la responsabilidad sobre ciclo de vida del ledger, consentimiento, controles de acceso, respaldo y retención.

## Uso

```python
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.omega12_verifiable_memory import VerifiableMemory
from examples.neogenesis_live_language_demo import run_demo

ledger = VerifiableMemory("/ruta/gestionada/por/la/aplicacion/ceunia.sqlite3")
memory = LivingMemoryEngine(ledger)
report = run_demo(memory_engine=memory)
assert report["persistence_verification"]["valid"] is True
```

La ruta es ilustrativa: la aplicación anfitriona debe proporcionar una ubicación y permisos adecuados. No guardar datos sensibles ni secretos en esta demo.

## Garantías verificadas por pruebas

1. Los eventos NEOLEX y Música Ω comparten una sola instancia de runtime.
2. Al suministrar Memoria Viva, ambos eventos se escriben en el ledger existente.
3. Tras cerrar y reabrir el ledger, el runtime restaura los eventos y conserva el mismo hash final.
4. Repetir la demo no duplica los eventos persistidos.
5. La adopción permanece `not_adopted`, la autorización `not_granted` y la ejecución `not_executed`.

## Límites

- La persistencia del evento no valida la verdad semántica de la hipótesis.
- Los candidatos NEOLEX y las partituras multimodales siguen siendo hipótesis; no se incorporan automáticamente al catálogo aprobado.
- No hay decodificación de audio, reproducción, control de luces ni conexión física.
- Esta prueba cubre reinicio/replay local de un ledger SQLite; no demuestra concurrencia multi-host, cifrado en reposo, despliegue productivo ni interoperabilidad universal.
- El consumidor debe definir consentimiento y minimización de datos antes de registrar observaciones reales.

## Estado de madurez

**Implementado y probado localmente:** conexión opcional al ledger Ω12 compartido, persistencia, restauración, verificación y no duplicación de los dos eventos de la demo.

**Pendiente de validación externa/operativa:** despliegue gestionado, controles de acceso, backup/restore en entorno objetivo, concurrencia multi-proceso y revisión de seguridad independiente.
