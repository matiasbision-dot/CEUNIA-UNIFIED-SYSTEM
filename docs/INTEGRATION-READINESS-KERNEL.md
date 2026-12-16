# CEUNIA Ω | Integration Readiness Kernel

**Estado:** código de preparación integrado en rama de trabajo; no activa conectores ni afirma conexiones productivas.

## Qué incorpora

- Catálogo explícito de proveedores y capacidades: GitHub, OpenAI, Microsoft Graph, Mercado Pago, PostHog, LangGraph, CrewAI, Google Cloud, AWS, NVIDIA, Meta XR, Salesforce, Slack y Stripe.
- Separación de dominios `CEUNIA_PLATFORM`, `ONECLICK` y `ECOSYSTEM_PARTNERS`.
- Comprobación de presencia de variables de entorno sin devolver ni registrar valores secretos.
- Clasificación de preparación: no configurado, credenciales presentes, autorización declarada no verificada y healthcheck pasado.
- Rechazo de proveedor fuera de allowlist, dominio incorrecto y capacidades no declaradas.
- Sobre de eventos minimizado con SHA-256, correlación y versión de esquema.

## Uso

```python
from core.integrations.readiness import (
    IntegrationDomain, IntegrationRegistry
)

registry = IntegrationRegistry()
report = registry.assess(
    "openai",
    IntegrationDomain.CEUNIA_PLATFORM,
    authorized_scopes=(),
)
print(report)
```

El informe nunca contiene secretos. No se debe pasar el valor de una credencial como dato de evento ni imprimir el entorno.

## Estados y límites

- `not_configured`: falta al menos una variable obligatoria.
- `credentials_present_authorization_pending`: variables obligatorias presentes, sin scopes declarados.
- `authorized_not_verified`: scopes declarados; aún no hay prueba de conectividad.
- `healthcheck_passed`: existe un registro estructurado de evidencia de healthcheck, validado por proveedor, dominio, emisor declarado, referencia, resultado y vigencia, junto con scopes declarados. Esta función no realiza el healthcheck ni verifica criptográficamente la identidad del emisor.

**Importante:**
- `authorized_scopes` sigue siendo una declaración del caller, no una autorización OAuth verificada por el proveedor.
- El booleano libre `healthcheck_passed=True` ahora se rechaza si no se aporta `HealthcheckEvidence`.
- La evidencia estructurada comprueba correspondencia de proveedor/dominio, referencia, resultado y vigencia temporal. No constituye una firma digital ni autentica por sí sola al adaptador.
- SHA-256 de un payload prueba consistencia del contenido respecto del hash calculado, no autoría, origen ni autorización.
- La madurez del catálogo no equivale a conexión: cada proveedor necesita su adaptador, credenciales válidas, autorización verificada y prueba operativa independiente.

## Próximas capas

1. Implementar adaptadores concretos por proveedor con OAuth/API y scopes mínimos.
2. Añadir secret manager por entorno, rotación y revocación.
3. Añadir contratos de webhook: firma, replay protection, deduplicación e idempotencia.
4. Ejecutar pruebas sandbox por proveedor y guardar evidencia sin datos sensibles.
5. Conectar métricas y trazas con PostHog y el ledger CEUNIA.
6. Habilitar producción proveedor por proveedor tras revisión humana y aceptación.

No se incluyen credenciales, llamadas de red, pagos, escrituras remotas ni despliegues automáticos.
