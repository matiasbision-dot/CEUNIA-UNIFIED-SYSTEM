# CEUNIA Ω — PostHog Observability Contract v1.0

**Fecha:** 14 de diciembre de 2026  
**Estado:** contrato de instrumentación y plan de implementación. Existe un adaptador local opcional en `ceunia_integrations/observability.py`; SDK en el runtime real, proyecto PostHog conectado y recepción de eventos aún no verificados.  
**Base:** rama de integración de ecosistema CEUNIA Ω.

## 1. Propósito

Incorporar PostHog como plataforma de observabilidad de producto y analítica operativa. PostHog recibe eventos mínimos y estructurados para medir adopción, recorridos, rendimiento y calidad. No gobierna decisiones, no concede permisos y no sustituye al Metaobservador ni al Punto Albedrío.

## 2. Límites de confianza

- **CEUNIA es la fuente de verdad** para identidad, consentimiento, autorización, estado de operaciones y decisiones.
- **PostHog es un consumidor analítico** de una proyección minimizada de eventos.
- No enviar conversaciones, prompts, respuestas de modelos, texto libre, nombres, emails, teléfonos, direcciones, identificadores oficiales, credenciales, tokens, datos de pago ni contenido del clúster interno de aprendizaje.
- No activar Session Replay, autocapture ni captura automática de formularios hasta una evaluación de privacidad específica. La configuración inicial debe ser explícita y de captura mínima.
- No usar PostHog para tomar decisiones automatizadas sobre personas ni para autorizar operaciones.
- Configurar retención, acceso por roles, región/proyecto y eliminación de datos conforme al análisis legal y operativo antes de producción.

## 3. Esquema de eventos v1

Todos los eventos llevan propiedades comunes permitidas:

| Propiedad | Tipo | Regla |
|---|---|---|
| `schema_version` | string | `1.0` |
| `environment` | enum | `local`, `test`, `staging`, `production` |
| `module` | enum/string controlado | módulo técnico, nunca texto libre |
| `correlation_id` | UUID aleatorio | no derivado de identidad personal |
| `duration_ms` | number opcional | entero no negativo |
| `outcome` | enum | `success`, `failure`, `timeout`, `denied`, `skipped` |
| `reason_code` | enum opcional | código técnico controlado, sin explicación libre |
| `release` | string opcional | versión desplegada |
| `source` | enum | `backend`, `web`, `mobile`, `worker`, `test` |

Eventos permitidos iniciales:

- `ceunia_module_invoked`: módulo y entorno.
- `ceunia_operation_completed`: resultado, duración y código de operación no personal.
- `ceunia_pa_evaluated`: `decision` en `act`, `wait`, `ask`, `abstain`; nunca contenido de razonamiento ni datos del usuario.
- `ceunia_integration_health`: proveedor lógico, disponibilidad y latencia.
- `ceunia_error_classified`: clase de error normalizada y release; sin stack trace ni payload sensible.
- `oneclick_request_stage_changed`: etapa controlada del flujo, sin descripción ni datos del solicitante.
- `oneclick_checkout_state_changed`: estado agregado del checkout; nunca importe, tarjeta, cuenta o identificador del proveedor.

No emitir eventos de identidad individual en la primera versión. Usar analítica agregada por entorno, módulo, versión y etapa. Si luego se requiere análisis por usuario, debe existir una evaluación de privacidad y consentimiento independiente.

## 4. Reglas de instrumentación

1. Instrumentar primero en backend, donde se conoce el resultado real.
2. Emitir solo eventos de lista permitida; bloquear por defecto propiedades desconocidas.
3. Aplicar allowlist de nombres y tipos de propiedades.
4. Redactar y validar antes de transmitir; no confiar en que el proveedor elimine datos sensibles.
5. Muestrear eventos de alta frecuencia; nunca muestrear eventos de seguridad críticos en el registro interno de CEUNIA.
6. Separar telemetría de producto de auditoría de seguridad. PostHog no es el registro legal o de auditoría principal.
7. Capturar errores como clases/códigos; no adjuntar mensajes con contenido de usuario ni trazas con secretos.
8. Desactivar captura automática y replay por defecto.
9. Añadir timeout, manejo de fallo y cola local acotada. Si PostHog no está disponible, el producto debe seguir funcionando.
10. No incluir API keys privadas en frontend ni en el repositorio. La clave pública de ingestión, si se usa en cliente, debe tener restricciones apropiadas y nunca habilitar operaciones administrativas.

## 5. Relación con Punto Albedrío y Metaobservador

Flujo: evento interno → validación de esquema → minimización/redacción → política de consentimiento → evaluación de destino → envío analítico → confirmación técnica → registro interno de envío.

Punto Albedrío puede recomendar enviar, diferir o abstenerse según consentimiento, sensibilidad, presupuesto y disponibilidad. No reemplaza la autorización. Metaobservador conserva el contexto de decisión dentro del entorno CEUNIA autorizado; PostHog recibe solo la proyección mínima.

## 6. Métricas iniciales

- invocaciones y resultados por módulo/versión/entorno;
- tasa de éxito y de timeout por operación;
- latencia p50/p95 por clase de operación;
- disponibilidad de integraciones;
- distribución de decisiones PA (`act`, `wait`, `ask`, `abstain`) sin perfilar personas;
- progresión agregada de etapas ONECLICK;
- estados agregados de checkout y conciliación, sin información financiera individual.

Las métricas deben definir denominador, ventana temporal, filtros de entorno y exclusión de pruebas. No declarar mejora, ROI o conversión hasta contar con eventos suficientes y definición validada.

## 7. Plan de implementación

### Fase A — preparación
- Confirmar organización y proyecto PostHog correctos.
- Confirmar región, entorno, retención, roles y política de acceso.
- Obtener las instrucciones oficiales del SDK para el lenguaje/runtime real del repositorio.
- Definir variables de entorno fuera de Git: host, project key y configuración de captura.
- Crear proyecto de prueba separado de producción.

### Fase B — adaptador CEUNIA
- Implementar una interfaz `TelemetrySink` desacoplada del proveedor.
- Implementar `PostHogTelemetrySink` detrás de feature flag.
- Añadir validador de allowlist, redacción y límites de tamaño.
- Añadir modo `noop` por defecto y modo `debug` local sin transmisión.
- No bloquear operaciones de negocio por fallos de analítica.

### Fase C — pruebas
- Pruebas unitarias de esquema, redacción y propiedades prohibidas.
- Prueba de que texto libre, email, teléfono, token y payload desconocido se rechazan.
- Pruebas de timeout, proveedor no disponible, reintentos y duplicados.
- Verificar en proyecto de prueba que solo llegan eventos permitidos.
- Revisar exportación/retención y eliminación con acceso autorizado.

### Fase D — despliegue gradual
- Activar solo en staging.
- Comparar eventos esperados vs recibidos y validar ausencia de datos sensibles.
- Habilitar producción por porcentaje o módulo, con kill switch.
- Revisar semanalmente volumen, costo, errores, retención y permisos.

## 8. Criterios de aceptación

La integración se considera **implementada en staging** solo si:
- el SDK corresponde al runtime real y está fijado a una versión compatible;
- la clave y el host se inyectan desde configuración segura;
- el adaptador aplica allowlist y redacción antes del envío;
- pruebas negativas demuestran que los datos prohibidos no salen;
- los fallos de PostHog no afectan las operaciones CEUNIA;
- los eventos aparecen en el proyecto de prueba con esquema esperado;
- existe procedimiento de apagado y eliminación.

La integración se considera **productiva** únicamente después de aprobación de privacidad/seguridad, verificación de configuración y prueba controlada en producción.

## 9. Estado y dependencias

Esta entrega documenta el contrato y el plan. No afirma que el usuario haya terminado la conexión de PostHog, que el SDK esté instalado, que existan eventos recibidos ni que el sistema esté desplegado. La ejecución requiere completar el onboarding de PostHog, conocer el runtime concreto y recibir/validar sus instrucciones de instalación.

**Próximo dato necesario:** instrucciones que muestra PostHog al elegir “Setup with your code agent”, o confirmación del lenguaje/runtime de la aplicación que se instrumentará.
