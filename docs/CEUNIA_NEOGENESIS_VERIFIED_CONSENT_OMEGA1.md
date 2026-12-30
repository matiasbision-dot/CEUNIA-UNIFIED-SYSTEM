# CEUNIA Neogénesis Ω³ · Consentimiento verificable v1

## Objetivo

Añadir una capa optativa y fail-closed de consentimiento verificable al ingreso de observaciones, reutilizando el ledger Ω12/Memoria Viva existente. No crea una base de datos paralela.

## Componentes

- `ConsentRegistry`: registra grants y revocaciones append-only en el ledger compartido.
- Cada grant declara un sujeto pseudónimo, un alcance exacto, una ventana de vigencia, un principal, una referencia de evidencia y un verificador.
- El material de prueba/atestación no se almacena en claro; se conserva su SHA-256 para trazabilidad.
- La autenticación de identidad y firma se delega a un verificador confiable inyectado. Sin verificador, la operación falla cerrada.
- `NeogenesisEngine(require_verified_consent=True)` exige una autorización activa para cada participante antes de agregar una observación al runtime.
- El evento conserva los IDs de los grants que justifican la observación, pero no los identificadores de entidades ni las referencias pseudónimas de sujeto.

## Ejemplo de configuración

```python
from ceunia.living_memory_engine import LivingMemoryEngine
from ceunia.neogenesis_consent import ConsentRegistry
from ceunia.neogenesis_engine import NeogenesisEngine
from ceunia.omega12_verifiable_memory import VerifiableMemory

ledger = VerifiableMemory("/ruta/administrada/por/la/aplicacion/ceunia.sqlite3")
memory = LivingMemoryEngine(ledger)

# La aplicación debe inyectar un verificador real que autentique identidad,
# clave, alcance y atestación. No usar un callback permisivo en producción.
registry = ConsentRegistry(
    memory,
    attestation_verifier=trusted_identity_and_signature_verifier,
    verifier_id="deployment-managed-verifier-v1",
)
engine = NeogenesisEngine(
    memory_engine=memory,
    consent_registry=registry,
    require_verified_consent=True,
)
```

## Alcance y límites

- El módulo implementa el contrato de registro, consulta, vigencia, revocación y gate de ingreso.
- El callback de CI es un fixture de prueba, no una identidad real ni una firma criptográfica de producción.
- No se implementa custodia de claves, emisión de credenciales, identidad legal, autenticación multifactor ni un proveedor de identidad concreto.
- Los modos existentes sin `require_verified_consent=True` mantienen compatibilidad y solo acreditan consentimiento declarado; no deben presentarse como consentimiento verificado.
- La revocación impide nuevas observaciones a partir de la evaluación temporal del registro. No borra ni reescribe eventos históricos. El tratamiento de datos ya registrados requiere una política de retención/redacción y evaluación legal separada.
- Los sujetos deben representarse mediante referencias pseudónimas gestionadas por la aplicación. No persistir nombres, correos, documentos ni otros identificadores directos.
- El ledger hash-chained es tamper-evident local; no equivale a firma digital, timestamp externo, cifrado en reposo ni almacenamiento inmutable ante un administrador privilegiado.

## Estado epistemológico

**Implementado en código y cubierto por pruebas unitarias/integración local:** grants con alcance exacto, ventanas temporales, rechazo sin verificador, rechazo de atestación inválida, revocación, autorización por participante y persistencia de referencias de grant en runtime.

**Pendiente de despliegue/validación:** integrar un verificador de identidad/firmas real, gestión de claves, controles ACL, cifrado, pruebas de concurrencia y revisión independiente. Hasta entonces, no declarar la identidad o consentimiento de personas reales como autenticados.
