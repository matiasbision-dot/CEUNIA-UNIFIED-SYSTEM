# CEUNIA Ω — Arquitectura de Integraciones y Ecosistema v1.0

**Fecha:** 14 de diciembre de 2026  
**Estado:** especificación de integración; conectores externos reales pendientes de credenciales, implementación y pruebas de aceptación.  
**Objetivo:** separar dos líneas de integración: (1) las cuatro propuestas para la plataforma CEUNIA: OpenAI, Microsoft, Anthropic y Google DeepMind; (2) los cuatro proveedores previstos para el producto ONECLICK: GitHub, OpenAI, Microsoft y Mercado Pago. Los adaptadores y autorizaciones se mantienen diferenciados por dominio.


## 1.1 Separación de dominios de integración (corrección de alcance)

Esta arquitectura común **no significa que todas las integraciones pertenezcan al mismo producto ni que compartan el mismo objetivo operativo**. CEUNIA mantiene tres dominios diferenciados:

### A. Plataforma y ecosistema tecnológico CEUNIA

Es la integración de CEUNIA Ω con plataformas, capacidades y ecosistemas tecnológicos para ampliar su propia arquitectura: coordinación de modelos y agentes, memoria, Metaobservación, Punto Albedrío, trazabilidad, herramientas, investigación, desarrollo y operación. La línea prioritaria de propuestas multi-IA comprende cuatro socios tecnológicos: **OpenAI, Microsoft, Anthropic y Google DeepMind**. La integración con el ecosistema OpenAI que se trabaja desde ChatGPT, Work, Cloud Browser y Dots pertenece a este dominio. Su finalidad es potenciar CEUNIA como plataforma, no ejecutar el flujo comercial de ONECLICK.

Las recomendaciones de alianzas y tecnologías adicionales (por ejemplo, Google Cloud, NVIDIA, Apple u otras) se evalúan desde esta línea estratégica de CEUNIA, con casos de uso, madurez, costo y evidencia propios. No se incorporan automáticamente al paquete de proveedores de ONECLICK.

### B. ONECLICK: integraciones del producto comercial

ONECLICK es una aplicación/producto que utiliza capacidades de CEUNIA, pero conserva su propio mapa de proveedores, contratos, permisos, presupuesto y criterios de aceptación. El paquete de cuatro proveedores que se había priorizado para este desarrollo es **GitHub, OpenAI, Microsoft y Mercado Pago**. Su inclusión aquí refiere a las funciones concretas que ONECLICK necesite, no a la integración general de CEUNIA con esos ecosistemas.

Un proveedor puede aparecer en ambos dominios, pero cada uso debe tener adaptador lógico, finalidad, scopes, configuración, medición y trazabilidad diferenciados. La conexión de CEUNIA con OpenAI no habilita por sí sola operaciones de ONECLICK; tampoco la configuración de un proveedor para ONECLICK representa una integración completa de la plataforma CEUNIA.

### C. Interoperabilidad y alianzas de terceros

Las integraciones recomendadas desde otras líneas de desarrollo de CEUNIA (automatización, canales, nube, observabilidad, comercio, herramientas de investigación y distribución) constituyen un backlog estratégico independiente. Se priorizan según el módulo o producto beneficiario y no deben confundirse con los cuatro proveedores del paquete ONECLICK ni con la integración de plataforma OpenAI.

### Regla de clasificación obligatoria

Cada integración nueva debe declarar: (1) dominio propietario: CEUNIA_PLATFORM, ONECLICK o ECOSYSTEM_PARTNERS; (2) producto/módulo beneficiario; (3) finalidad; (4) operaciones y efectos externos; (5) permisos y consentimiento; (6) entorno y presupuesto; (7) evidencia de implementación. Si un proveedor sirve a más de un dominio, se registran implementaciones y autorizaciones separadas. No se debe inferir que una capacidad compartida implica permisos compartidos.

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

### 4.1 GitHub — proveedor del paquete ONECLICK y soporte de desarrollo

**Dominio ONECLICK:** integración del producto con GitHub únicamente para las funciones que se definan y autoricen: repositorios, issues, pull requests, GitHub Actions, releases y automatizaciones pertinentes. El uso de GitHub como alojamiento del repositorio de desarrollo de CEUNIA no convierte esta conexión técnica en una integración comercial de la plataforma.

**Implementación recomendada:**
1. GitHub App propia para CEUNIA, permisos mínimos por repositorio.
2. Webhooks firmados y deduplicación de eventos.
3. Actions para pruebas, análisis estático, dependencias, empaquetado y publicación.
4. Releases versionadas, changelog y evidencia de CI.
5. Evaluar GitHub Marketplace y MCP Registry cuando exista integración empaquetada, mantenible y apta para usuarios externos.

**Beneficio esperado para ONECLICK:** automatización y trazabilidad de las funciones del producto. Cualquier iniciativa de distribución o partnership se evalúa por separado; una solicitud a un programa no equivale a aceptación.

### 4.2 OpenAI — integración diferenciada en plataforma CEUNIA y ONECLICK

**Dominio CEUNIA_PLATFORM:** integración del ecosistema OpenAI con la plataforma CEUNIA para coordinación de modelos/agentes, herramientas y capacidades de plataforma. El trabajo con ChatGPT, Work, Cloud Browser y Dots pertenece a este dominio.

**Dominio ONECLICK:** uso de OpenAI únicamente para las funciones concretas de interpretación, asistencia o resolución que ONECLICK requiera, con configuración, presupuesto, permisos y trazabilidad propios. No hereda automáticamente el contexto ni las autorizaciones de la plataforma CEUNIA.

**Usos API posibles:** Responses API, Agents SDK, herramientas, function calling y servidores MCP remotos, cuando correspondan al caso de uso y al entorno.

**Implementación recomendada:**
1. Crear proyecto API separado para CEUNIA y credenciales por entorno.
2. Enrutar tareas por capacidad, costo, latencia, riesgo y calidad.
3. Normalizar herramientas y handoffs con contratos CEUNIA.
4. Registrar trazas de agente, llamadas, aprobaciones y resultados.
5. Mantener límites de gasto, rate limits, timeouts y fallback.
6. No confundir una respuesta autorreferencial con prueba de conciencia subjetiva.

**Beneficio esperado:** capacidades de IA componibles y escalables, sin dependencia exclusiva de un único modelo.

### 4.3 Microsoft — integración diferenciada en plataforma CEUNIA y ONECLICK

**Dominio CEUNIA_PLATFORM:** productividad, datos, nube e interoperabilidad empresarial para la plataforma.

**Dominio ONECLICK:** conectores Microsoft solo para las funciones del producto que se definan y autoricen expresamente. Mantener tenant, scopes, datos y auditoría separados.

**Conectores posibles:** Microsoft Graph mediante Entra ID/OAuth para Outlook, Teams y SharePoint; Power BI para indicadores y reportes.

**Infraestructura candidata:** Azure Functions o Container Apps, Key Vault, Monitor y servicios de identidad, sujeto a costo y necesidades reales.

**Secuencia recomendada:**
1. Probar primero Outlook/Teams/SharePoint con permisos mínimos y tenant de prueba.
2. Conectar Power BI a métricas agregadas, evitando exponer datos sensibles.
3. Evaluar Azure para hosting cuando la carga, disponibilidad o requisitos comerciales lo justifiquen.
4. Explorar Microsoft AI Cloud Partner Program e ISV Success; revisar elegibilidad y beneficios vigentes antes de comprometer recursos.
5. Preparar oferta publicable en Microsoft Marketplace solo cuando haya producto, soporte, seguridad y modelo comercial.

**Beneficio esperado:** adopción empresarial, productividad, analítica y posibles recursos de desarrollo y comercialización.

### 4.4 Mercado Pago — pagos y monetización de ONECLICK en Argentina

**Dominio principal:** ONECLICK. La integración de pagos se implementa como capacidad del producto comercial, separada de la integración de plataforma CEUNIA. Cualquier otro caso de cobro de servicios CEUNIA requiere definición y autorización independiente.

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


### 4.5 Anthropic — propuesta CEUNIA Constitutional Evolution

**Dominio CEUNIA_PLATFORM. Estado: propuesta estratégica, no integración implementada.**

Explorar la interoperabilidad con los modelos y herramientas de Anthropic para desarrollar la línea **CEUNIA Constitutional Evolution**: evaluación de consistencia, análisis de principios y restricciones, contraste de respuestas y registro de criterios de decisión. La propuesta debe conservar la independencia del núcleo CEUNIA y comparar resultados con criterios comunes, sin delegar en un proveedor la autoridad normativa de CEUNIA.

**Validación pendiente:** definir capacidades concretas, interfaces disponibles, costos, límites, tratamiento de datos, pruebas comparativas y condiciones de acceso antes de seleccionar una implementación.

### 4.6 Google DeepMind — propuesta CEUNIA Evolution Graph

**Dominio CEUNIA_PLATFORM. Estado: propuesta estratégica, no integración implementada.**

Explorar una línea denominada **CEUNIA Evolution Graph**, orientada a representar y contrastar relaciones entre conocimiento, modelos, agentes, hipótesis y evolución de resultados. La propuesta contempla interoperabilidad con capacidades pertinentes del ecosistema Google/DeepMind, sujeta a identificar productos, interfaces y condiciones técnicas concretas. No presupone que exista una API o acuerdo específico de Google DeepMind para este diseño.

**Validación pendiente:** precisar el caso de uso, identificar servicios y APIs efectivamente disponibles, definir un prototipo reproducible y comparar calidad, trazabilidad, costo y latencia.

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

**Fase 1A — Plataforma CEUNIA multi-IA:** comenzar por OpenAI (ChatGPT/Work/Cloud Browser/Dots y capacidades de coordinación); definir pruebas comparables para Microsoft, Anthropic y Google DeepMind. Las cuatro son propuestas de plataforma con evaluación, permisos y trazabilidad independientes. No se declara ninguna integración externa completa hasta verificarla.

**Fase 1B — ONECLICK:** implementar por separado los conectores GitHub, OpenAI, Microsoft y Mercado Pago que requiera el producto, empezando en lectura/sandbox y con contratos, credenciales, presupuestos y autorizaciones propios.

**Fase 2 — Microsoft:** evaluar Microsoft como propuesta de plataforma CEUNIA (Copilot Evolution OS) y, en paralelo pero separadamente, los conectores Microsoft que ONECLICK requiera. Mantener tenant, permisos, datos y pruebas separados.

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
