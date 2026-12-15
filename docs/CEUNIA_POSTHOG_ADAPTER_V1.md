# CEUNIA Ω — PostHog telemetry adapter v1.0

**Estado:** documentación de la integración. El código del adaptador está en la rama de revisión `integration/posthog-telemetry-adapter-v1`; todavía no forma parte de `main` ni existe conexión externa activa.

## Activación

Instalar el SDK oficial en el entorno Python que ejecuta CEUNIA:

```bash
python -m pip install posthog
```

Configurar fuera del repositorio:

- `CEUNIA_TELEMETRY_ENABLED=true`
- `CEUNIA_ENVIRONMENT=staging`
- `POSTHOG_PROJECT_API_KEY` = clave de ingestión del proyecto aprobado
- `POSTHOG_HOST` = host regional informado por PostHog

El adaptador no se activa si falta configuración. En local/staging emite una advertencia; en producción queda desactivado. No contiene claves ni valores de proyecto.

## Uso

```python
from ceunia_integrations.observability import PostHogTelemetrySink

telemetry = PostHogTelemetrySink.from_env()
telemetry.capture("ceunia_pa_evaluated", {
    "module": "router",
    "environment": "staging",
    "correlation_id": "UUID-generado-para-esta-operacion",
    "decision": "wait",
    "source": "backend",
})
```

Sustituir el UUID ilustrativo por un UUID real generado por CEUNIA. Los fallos analíticos no interrumpen el flujo de negocio.

## Privacidad y límites

- Allowlist estricta de eventos y propiedades.
- Rechazo de campos desconocidos y valores fuera de enumeraciones.
- No admite prompts, respuestas, texto libre, identidad personal, direcciones, datos financieros, credenciales, trazas ni contenido del clúster interno.
- Identificador anónimo aleatorio por instancia del sink; no se emiten perfiles individuales.
- Autocapture y Session Replay no se habilitan.
- PostHog es analítica, no registro de auditoría ni motor de autorización.

## Prueba y aceptación

```bash
python -m unittest tests.test_observability -v
```

Para declarar conectada la integración, aún se debe instalar el SDK en el runtime real, aprobar el proyecto de destino, inyectar su clave/host en el entorno, enviar un evento sintético en staging y verificar su recepción en PostHog.
