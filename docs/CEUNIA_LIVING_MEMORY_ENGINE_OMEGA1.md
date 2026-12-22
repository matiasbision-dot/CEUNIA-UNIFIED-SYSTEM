# CEUNIA Living Memory Engine Ω1

**Estado:** implementación local en rama de desarrollo; pendiente de CI y revisión.  
**Base:** CEUNIA Ω12 VerifiableMemory (SQLite, eventos append-only y hash chain).  
**Alcance:** memoria episódica, recuperación textual, relaciones, revisión de candidatos y redacción trazable.

## Qué funciona en esta versión

- Persistencia en un archivo SQLite indicado al iniciar el servicio.
- Registro de episodios, hechos, procedimientos y candidatos de aprendizaje.
- Metadatos: identificador, tipo, fuente, fecha UTC, confianza declarada, etiquetas, referencias de evidencia, estado y supersesión.
- Recuperación local por coincidencia textual, etiquetas, tipo y estado. No usa embeddings ni servicios externos.
- Relaciones explícitas entre recuerdos.
- Correcciones que crean un nuevo recuerdo y enlazan el anterior mediante `supersedes`; el historial previo no se sobrescribe.
- Estados observados, candidato, aprobado, obsoleto y en cuarentena.
- Consolidación únicamente mediante una revisión explícita.
- Redacción de contenido a través de Ω12, conservando metadatos hash y dejando constancia de la redacción.
- Integración con Evolution Runtime: recupera recuerdos por capacidad antes de planificar y registra un episodio con hash/evidencia tras una ejecución completada.

## Uso local

```python
from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia.living_memory_engine import LivingMemoryEngine

ledger = VerifiableMemory("data/ceunia_memory.sqlite3")
memory = LivingMemoryEngine(ledger)

episode = memory.store(
    content="La revisión humana debe preceder a la ejecución.",
    memory_type="procedure",
    source="CEUNIA governance",
    confidence=0.95,
    tags=["governance", "approval"],
    evidence_refs=["policy-review-001"],
)

print(memory.retrieve("human execution", tags=["governance"]))
print(memory.verify())
ledger.close()
```

## Operación por terminal

Desde la raíz del repositorio:

```bash
# 1. Inicializar y verificar la base persistente
python -m ceunia.memory_cli init

# 2. Guardar un episodio
python -m ceunia.memory_cli store \
  --content "La revisión humana precede a la ejecución" \
  --source "operador-ceunia" \
  --type procedure --tag governance --tag approval

# 3. Recuperar recuerdos
python -m ceunia.memory_cli search "revisión humana" --tag governance

# 4. Registrar un candidato de aprendizaje
python -m ceunia.memory_cli store \
  --content "La estrategia A mejoró el resultado en el experimento E" \
  --source "experimento-E" --type learning_candidate \
  --evidence run-E-01 --evidence run-E-02

# 5. Revisar y aprobar explícitamente ese candidato
python -m ceunia.memory_cli search "estrategia A" --include-candidates
python -m ceunia.memory_cli review ID_DEL_RECUERDO \
  --decision approve --reviewer operador \
  --rationale "Evidencia reproducida y revisada" \
  --evidence run-E-01 --evidence run-E-02

# 6. Verificar integridad
python -m ceunia.memory_cli init

# 7. Redactar contenido cuando corresponda
python -m ceunia.memory_cli forget ID_DEL_RECUERDO --reason "solicitud de eliminación"
```

La base por defecto queda en `data/ceunia_memory.sqlite3`. Se puede cambiar con `--db /ruta/absoluta/memoria.sqlite3` antes del subcomando. No sincronizar ni versionar el archivo SQLite en Git. Protegerlo con permisos del sistema operativo y backups cifrados gestionados fuera del repositorio.

## Aprendizaje con control

```python
candidate = memory.store(
    content="La ruta A redujo la latencia en el experimento X.",
    memory_type="learning_candidate",
    source="experiment-X",
    confidence=0.7,
    evidence_refs=["run-X-01", "run-X-02"],
)
# El candidato no aparece en la recuperación normal.
memory.consolidate(
    candidate["memory_id"],
    reviewer="human-reviewer",
    rationale="Reproducido en dos ejecuciones comparables.",
    evidence_refs=["run-X-01", "run-X-02"],
)
```

La frecuencia o repetición no prueba causalidad. La aprobación registra una decisión de revisión, no una verdad universal ni una actualización de pesos del modelo.

## Integración del runtime

`EvolutionRuntime(memory, adapters, memory_engine=None)` mantiene compatibilidad con la llamada anterior. Si no se suministra un motor, crea uno sobre el mismo ledger Ω12. La planificación consulta recuerdos por capacidad y registra sus identificadores en CER. Una ejecución completada añade un episodio de metadatos y hash, no el prompt ni la respuesta íntegra.

Punto Albedrío sigue siendo consultivo: memoria y recuperación no autorizan ejecución, no cambian políticas y no conceden autonomía.

## Privacidad, integridad y límites

- El llamador debe obtener consentimiento, minimizar datos y evitar secretos o datos personales sensibles sin política explícita.
- El contenido de recuerdos se almacena localmente en SQLite. La memoria no cifra la base por sí sola.
- Ω12 aporta una cadena hash local; no es firma digital, sello de tiempo independiente ni prueba de autoría o veracidad.
- La redacción elimina el payload de la tabla de contenido, pero conserva hashes/metadatos y no demuestra borrado físico seguro de backups o copias.
- La búsqueda es textual y determinista. No hay comprensión semántica profunda, embeddings, aprendizaje automático ni inferencia causal.
- No hay sincronización federada Ω13 en esta etapa.
- Para producción faltan identidad autenticada, control de acceso por usuario/tenant, cifrado y gestión de claves, backups/restauración probados, retención, concurrencia, migraciones y observabilidad.

## Automatización de pruebas

Se agregó `.github/workflows/ceunia-memory-ci.yml`. Se activa en pushes a esta rama y en pull requests dirigidos a `main`; compila sintácticamente `ceunia/` y `tests/` y ejecuta la suite completa con unittest en Python 3.11. La configuración ya está en la rama, pero no hay una corrida visible todavía. Confirmar en la pestaña Actions antes de considerar la validación aprobada.

## Pruebas

```bash
python -m unittest tests.test_living_memory_engine tests.test_evolution_runtime -v
```

La implementación solo debe considerarse validada para los comportamientos cubiertos cuando CI ejecute las pruebas en la rama. No equivale a despliegue productivo.
