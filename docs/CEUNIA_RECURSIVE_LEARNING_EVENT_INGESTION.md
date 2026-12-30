# CEUNIA Ω · Conector de eventos al metaaprendizaje recursivo

**Estado:** adaptador integrado en `main` mediante PR #357. CI del HEAD exacto aprobado: 9 pruebas específicas, 1.515 pruebas generales (2 omitidas) y 17 workflows asociados exitosos. La conexión a un proveedor real y el despliegue del receptor siguen pendientes.

## Flujo implementado

`ProviderAdapter.normalize_event` → `EventEnvelope` + payload → allowlist de proveedor/dominio/tipo de evento → validación de sensibilidad, tamaño y hash del payload → autorización exacta → extracción de una métrica numérica permitida → `RecursivePredictiveMetaLearner.observe` → persistencia verificable Ω12.

El adaptador:
- recibe eventos ya normalizados; no consulta APIs ni inventa eventos;
- exige un callback de autorización confiable, allowlists explícitas y un ledger Ω12 persistente;
- solo acepta sensibilidad `public` o `internal`;
- extrae exclusivamente el campo numérico configurado para cada tipo de evento;
- verifica SHA-256 del payload canónico y limita su tamaño;
- no persiste el payload original, el ID externo ni texto libre;
- genera una referencia de evento seudónima y una clave de idempotencia determinista;
- recupera el estado del predictor desde Ω12 y trata redeliveries como duplicados idempotentes;
- rechaza eventos no autorizados, no permitidos, fuera de orden o con contenido inválido.

## Uso

El host debe construir un `EventEnvelope` desde un adaptador de proveedor ya autenticado y pasar el payload recibido. La clase `ConsentRegistryAuthorizer` conecta el adaptador con `ConsentRegistry` y exige que ambos compartan el mismo ledger Ω12. El registro debe haberse construido con un verificador de attestations real y confiable. No se debe usar un callback que simplemente devuelva `True` fuera de pruebas.

La autorización se consulta con:
- sujeto/contexto: el sobre normalizado recibido por el host;
- scope exacto: `recursive_meta_learning:{provider}:{product_id}:{event_type}`;
- instante: `occurred_at` UTC del evento.

## Configuración mínima de un host

```python
from ceunia.recursive_meta_learning import RecursivePredictiveMetaLearner
from ceunia.integration.recursive_learning_event_adapter import (
    ConsentRegistryAuthorizer, RecursiveLearningEventAdapter,
)
from ceunia.omega12_verifiable_memory import VerifiableMemory
from ceunia_integrations.contracts import Provider, IntegrationDomain

ledger = VerifiableMemory("ceunia_memory.sqlite3")
learner = RecursivePredictiveMetaLearner(ledger=ledger)

adapter = RecursiveLearningEventAdapter(
    learner=learner,
    authorize=ConsentRegistryAuthorizer(
        consent_registry, subject_ref_resolver=lambda event: event.tenant_id
    ),
    metric_fields={"metric.observed": "duration_ms"},
    allowed_providers={Provider.GITHUB},
    allowed_domains={IntegrationDomain.CEUNIA_PLATFORM},
)
# adapter.ingest(normalized_event_envelope, raw_event_payload)
```

## Límite de integración externa

Este componente cierra el seam interno de ingestión. No instala ni configura un webhook, un worker, un scheduler ni una conexión de red con GitHub, PostHog u otro proveedor. Tampoco prueba que un proveedor haya enviado eventos reales. Eso requiere activar el adaptador externo autenticado, registrar el endpoint en el proveedor y verificar una entrega real en staging.

## Seguridad y madurez

- SHA-256 de identificadores es seudonimización, no anonimización garantizada.
- El callback de autorización es un límite de confianza: debe fallar cerrado y validar consentimiento vigente, identidad, scope y revocación.
- El adaptador serializa las llamadas dentro de una instancia; desplegar un único escritor activo por learner/ledger. No hay bloqueo distribuido entre procesos o hosts.
- Ω12 sigue siendo SQLite local con cadena hash; requiere configuración operativa de backups, cifrado, ACL, retención y recuperación.
- El motor aprende predicción escalar, no causalidad ni decisiones autónomas de alto impacto.
- No se ejecutan acciones externas ni se modifica el estado del proveedor.
