# CEUNIA Ω | Integration Readiness Kernel

**Estado:** kernel de preparación y adaptador PostHog opcional presentes en `main`. La presencia del código no demuestra que el proyecto externo haya recibido eventos ni que otros proveedores estén conectados.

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

## PostHog: estado de implementación veraz

El repositorio contiene `ceunia_integrations/observability.py`, un adaptador opcional y desacoplado:
- Telemetría desactivada por defecto mediante `CEUNIA_TELEMETRY_ENABLED`.
- Si faltan `POSTHOG_PROJECT_API_KEY` o `POSTHOG_HOST`, utiliza `NoopTelemetrySink`.
- Eventos y propiedades están sujetos a listas permitidas y validación de tipos.
- No admite prompts, texto libre, identificadores personales, pagos, credenciales ni datos del clúster interno de aprendizaje.
- Los errores de analítica no deben interrumpir operaciones de negocio.

**No demostrado todavía:** credenciales válidas, envío desde el runtime desplegado, recepción del evento en el proyecto PostHog, dashboards/alertas productivos o integración de todos los servicios. La prueba unitaria con cliente simulado no equivale a una recepción externa.

### Verificación mínima para habilitar staging

1. Configurar el secreto de proyecto y host en un entorno staging protegido; nunca en el repositorio.
2. Mantener Session Replay y autocaptura desactivados.
3. Enviar un único evento sintético con identificador de correlación UUID no personal.
4. Confirmar su recepción mediante consulta en el proyecto correcto.
5. Guardar evidencia técnica sin incluir la clave ni datos de usuario.
6. Desactivar la bandera si la validación falla; la aplicación debe continuar con `NoopTelemetrySink`.

### Integración GitHub → PostHog (Data Warehouse)

PostHog también documenta una fuente de Data Warehouse para sincronizar issues, pull requests y commits de GitHub. Es una integración distinta de la captura de eventos del SDK: requiere vincular GitHub mediante OAuth recomendado o token, seleccionar repositorios y tablas, y configurar la frecuencia/modo de sincronización. Debe evaluarse como una vía separada, con permisos mínimos y sin confundir sincronización analítica con CI/CD. Referencia: https://posthog.com/docs/data-pipelines/sources/github.

## Próximas capas

1. Implementar adaptadores concretos por proveedor con OAuth/API y scopes mínimos.
2. Añadir secret manager por entorno, rotación y revocación.
3. Añadir contratos de webhook: firma, replay protection, deduplicación e idempotencia.
4. Ejecutar pruebas sandbox por proveedor y guardar evidencia sin datos sensibles.
5. Conectar métricas y trazas con PostHog y el ledger CEUNIA.
6. Habilitar producción proveedor por proveedor tras revisión humana y aceptación.

No se incluyen credenciales, llamadas de red, pagos, escrituras remotas ni despliegues automáticos.
