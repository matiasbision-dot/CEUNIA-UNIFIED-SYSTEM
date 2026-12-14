# CEUNIA Ω — Arquitectura de Integraciones y Ecosistema v1.0

**Fecha:** 14 de diciembre de 2026  
**Estado:** especificación de integración; conectores externos reales pendientes de credenciales, implementación y pruebas de aceptación.  
**Objetivo:** conectar GitHub, OpenAI, Microsoft y Mercado Pago mediante contratos comunes, sin acoplar el núcleo CEUNIA a un proveedor.

## 1. Principio de diseño

CEUNIA no será una suma de integraciones aisladas. Será un plano de orquestación interoperable con adaptadores reemplazables, identidad y permisos explícitos, eventos trazables y supervisión humana.

Cada integración debe aportar al menos una capacidad medible: desarrollo, inteligencia, operación, ingresos, distribución, visibilidad, analítica o reducción de costos.

## 2. Arquitectura lógica

`Canales / Productos → API Gateway → Identidad y Consentimiento → Orquestador CEUNIA → Adaptadores → Proveedores`

Capas transversales:
- **Punto Albedrío (PA):** evalúa si actuar, esperar, pedir autorización o abstenerse. No concede permisos ni ejecuta por sí mismo.
- **Metaobservación:** registra intención, contexto, política aplicada, decisión, resultado y desviaciones.
- **Memoria y aprendizaje:** conserva trazabilidad; los hallazgos negativos se mantienen en el clúster interno restringido, no en la documentación pública.
- **Política de seguridad:** mínimo privilegio, OAuth, secretos fuera del repositorio, límites de gasto, allowlists, idempotencia y revocación.
- **Observabilidad:** logs estructurados, métricas, alertas, correlación de eventos y auditoría.

## 3. Contrato común de adaptadores

Cada conector implementará:
- `capabilities()`: capacidades disponibles y versión.
- `authorize(scope)`: autorización explícita y alcance mínimo.
- `healthcheck()`: disponibilidad sin efectos secundarios.
- `execute(action, payload, idempotency_key)`: operación tipada, validada y con autorización.
- `normalize_event(event)`: normalización a un sobre común.
- `revoke()`: revocación o desconexión segura.

Sobre común de evento: `event_id`, `provider`, `tenant_id`, `resource_type`, `event_type`, `occurred_at`, `received_at`, `correlation_id`, `schema_version`, `source_reference`, `payload_hash`, `sensitivity`.

No almacenar tokens, secretos, datos completos de tarjetas ni datos personales innecesarios en logs.

## 4. Integraciones prioritarias

### 4.1 GitHub — sistema de desarrollo y distribución técnica

**Usos:** repositorios, issues, pull requests, GitHub Actions, releases, revisión de cambios, SBOM y seguridad.

**Implementación recomendada:**
1. GitHub App propia para CEUNIA, permisos mínimos por repositorio.
2. Webhooks firmados y deduplicación de eventos.
3. Actions para pruebas, análisis estático, dependencias, empaquetado y publicación.
4. Releases versionadas, changelog y evidencia de CI.
5. Evaluar GitHub Marketplace y MCP Registry cuando exista integración empaquetada, mantenible y apta para usuarios externos.

**Beneficio esperado:** distribución entre desarrolladores, credibilidad técnica, automatización y trazabilidad. La solicitud al programa Technology Partners no equivale a aceptación. GitHub indica que busca un producto comercialmente disponible, una integración de valor claro y capacidad para construirla, protegerla y mantenerla.

### 4.2 OpenAI — capa de modelos y agentes

**Usos:** Responses API, Agents SDK, herramientas, function calling y servidores MCP remotos.

**Implementación recomendada:**
1. Crear proyecto API separado para CEUNIA y credenciales por entorno.
2. Enrutar tareas por capacidad, costo, latencia, riesgo y calidad.
3. Normalizar herramientas y handoffs con contratos CEUNIA.
4. Registrar trazas de agente, llamadas, aprobaciones y resultados.
5. Mantener límites de gasto, rate limits, timeouts y fallback.
6. No confundir una respuesta autorreferencial con prueba de conciencia subjetiva.

**Beneficio esperado:** capacidades de IA componibles y escalables, sin dependencia exclusiva de un único modelo.

### 4.3 Microsoft — productividad, datos y nube

**Conectores de trabajo:** Microsoft Graph mediante Entra ID/OAuth para Outlook, Teams y SharePoint; Power BI para indicadores y reportes.

**Infraestructura candidata:** Azure Functions o Container Apps, Key Vault, Monitor y servicios de identidad, sujeto a costo y necesidades reales.

**Secuencia recomendada:**
1. Probar primero Outlook/Teams/SharePoint con permisos mínimos y tenant de prueba.
2. Conectar Power BI a métricas agregadas, evitando exponer datos sensibles.
3. Evaluar Azure para hosting cuando la carga, disponibilidad o requisitos comerciales lo justifiquen.
4. Explorar Microsoft AI Cloud Partner Program e ISV Success; revisar elegibilidad y beneficios vigentes antes de comprometer recursos.
5. Preparar oferta publicable en Microsoft Marketplace solo cuando haya producto, soporte, seguridad y modelo comercial.

**Beneficio esperado:** adopción empresarial, productividad, analítica y posibles recursos de desarrollo y comercialización.

### 4.4 Mercado Pago — pagos y monetización en Argentina

**Primer caso:** ONECLICK, servicios digitales CEUNIA y cobros de operaciones autorizadas.

**Ruta técnica recomendada:**
1. Empezar por Checkout Pro vía Orders API en sandbox.
2. Usar `X-Idempotency-Key` única por intento y guardar la relación entre orden CEUNIA y orden del proveedor.
3. Procesar Webhooks por HTTPS, validar firma/origen y deduplicar eventos.
4. Consultar el estado de la orden en la API antes de confirmar una operación crítica.
5. Separar estados: `CREATED`, `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED`, `REFUNDED`.
6. Incorporar reembolsos y suscripciones después de aprobar el flujo inicial.
7. Nunca almacenar credenciales en el frontend ni marcar un pago como aprobado por la sola redirección del navegador.

**Beneficio esperado:** cobro local, menor fricción de compra, suscripciones y monetización trazable.

La integración de pagos no autoriza automáticamente la ejecución de una compra, pedido o contratación. El consentimiento, presupuesto, confirmación y política de devolución deben quedar explícitos.

## 5. Integraciones adicionales para evaluar

| Integración | Oportunidad | Prioridad |
|---|---|---|
| n8n / Power Automate | Automatización entre sistemas y procesos de pymes | Alta |
| WhatsApp Business Platform | Distribución, atención y entrada de ONECLICK | Alta |
| Google Workspace | Interoperabilidad con clientes fuera de Microsoft | Media |
| Stripe | Cobro internacional si el mercado lo requiere | Media |
| Cloudflare | Seguridad perimetral, DNS, workers y protección | Media |
| PostHog / OpenTelemetry | Analítica de producto y observabilidad | Alta |
| MCP Registry / servidores MCP | Descubrimiento de herramientas y distribución | Alta |
| Shopify | Comercio y catálogo cuando el caso de uso lo justifique | Selectiva |

Estas son candidatas de arquitectura, no conexiones ya realizadas ni acuerdos comerciales.

## 6. Seguridad y Punto Albedrío

Toda operación con efectos externos debe pasar por:
1. Identidad autenticada.
2. Consentimiento y permisos del usuario/tenant.
3. Validación de alcance, presupuesto y política.
4. Evaluación PA: actuar, esperar, pedir confirmación o abstenerse.
5. Ejecución idempotente.
6. Verificación independiente del resultado.
7. Registro de evidencia y posibilidad de revocación.

PA recomienda y gobierna el paso de decisión; no sustituye la autorización del usuario ni los controles del proveedor.

## 7. Métricas de valor

Medir por integración:
- tiempo de implementación y mantenimiento;
- disponibilidad y tasa de error;
- latencia p50/p95;
- costo por operación y por tarea completada;
- conversión de checkout y pagos conciliados;
- operaciones duplicadas o no autorizadas (objetivo: cero);
- tareas resueltas sin intervención y tasa de escalamiento;
- adopción, retención, activación y referencias;
- incidencias de seguridad y tiempo de recuperación.

No declarar ROI, ingresos o visibilidad ganada antes de medirlos.

## 8. Plan de ejecución por etapas

**Fase 0 — Base común:** contratos, identidad, configuración por entorno, secretos, logs, idempotencia y simuladores.

**Fase 1 — GitHub + OpenAI:** automatización CI, agente de auditoría en modo lectura, trazas y evaluación reproducible.

**Fase 2 — Microsoft:** Graph/Teams/SharePoint/Outlook y Power BI con tenant de prueba.

**Fase 3 — Mercado Pago:** Checkout Pro Orders API sandbox, webhooks, conciliación y pruebas de reintento.

**Fase 4 — Distribución:** GitHub App/Marketplace/MCP Registry, Microsoft Marketplace y alianzas pertinentes, cada una sujeta a criterios de admisión.

**Fase 5 — Escala:** multi-tenant, aislamiento, cuotas, observabilidad, soporte, SLA y controles de costos.

## 9. Criterios de salida a producción

No pasar a producción hasta contar con:
- pruebas unitarias, integración y contract tests;
- pruebas de reintento, duplicados, timeout y caída del proveedor;
- revisión de OAuth/scopes, secretos y permisos;
- conciliación de operaciones y pruebas de recuperación;
- documentación de privacidad, retención y soporte;
- aprobación humana de acciones sensibles;
- rollback y kill switch;
- evidencia de sandbox y checklist de aceptación.

## 10. Estado de madurez y límites

Esta versión es una especificación y hoja de ruta. El repositorio ya contiene núcleo sandbox ONECLICK y contratos iniciales de adaptadores, pero el README indica que no está conectado a proveedores reales de pagos ni delivery. Esta PR no crea credenciales, no conecta cuentas, no realiza pagos, no despliega infraestructura y no confirma membresías de programas de partners.

**Regla:** primero interoperabilidad segura y evidencia; después distribución, monetización y escala.
