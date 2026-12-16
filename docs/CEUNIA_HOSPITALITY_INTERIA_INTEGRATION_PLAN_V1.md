# CEUNIA Ω — Plan de integración modular Hospitality / INTER-IA

**Fecha:** 16 de diciembre de 2026  
**Rama:** `integration/hospitality-adapters-2026-12-16`  
**Estado:** propuesta técnica en rama aislada; no implica código externo copiado, servicios conectados ni operación hotelera productiva.  
**Objetivo:** incorporar capacidades hoteleras al ecosistema comercial **ONECLICK (All in One Click)** mediante CEUNIA Hospitality e INTER-IA, sin fusionar repositorios heterogéneos ni ceder el gobierno del núcleo CEUNIA.

## 1. Decisión ejecutiva

**ONECLICK es una plataforma comercial integral: “All in One Click”.** No se limita a hotelería ni a una vertical. Reúne hoteles, pizzas, bebidas, helados, gastronomía, comercios, servicios y nuevas categorías que se incorporen. La experiencia se organiza desde un único punto de entrada para descubrir, comparar, solicitar y contratar ofertas.

La separación arquitectónica es funcional, no por rubro:

- **ONECLICK:** producto y experiencia comercial integral, catálogo multi categoría, descubrimiento, selección, carrito/solicitud y operaciones del usuario.
- **CEUNIA Ω:** núcleo inteligente que coordina agentes, proveedores y flujos mediante INTER-IA; aporta contexto, Metaobservación, evaluación, Punto Albedrío, permisos, trazabilidad CER y aprendizaje.
- **CEUNIA Hospitality:** módulo especializado en hotelería. Sus capacidades se exponen mediante contratos/adaptadores y quedan disponibles para ONECLICK, sin convertir Hospitality en un producto comercial separado obligatorio.
- **Proveedores externos:** fuentes de inventario, tarifas, reservas, pagos, voz, mensajería y logística. Son conectores reemplazables, no la autoridad central del ecosistema.

Por lo tanto, la integración de proveedores hoteleros habilita la categoría **Hoteles** dentro de ONECLICK. No crea una frontera de producto entre ONECLICK y CEUNIA Hospitality. La misma arquitectura permitirá sumar otras categorías sin rediseñar el núcleo.

La integración prioriza interoperabilidad por API/MCP y extracción selectiva de componentes. No se recomienda importar repositorios completos ni mezclar sus bases de datos, credenciales o modelos de autorización. Cada proveedor mantiene scopes, contratos, presupuestos, límites y autorizaciones propios.

## 2. Auditoría inicial de candidatos

| Repositorio | Evidencia revisada | Licencia observada | Decisión |
|---|---|---|---|
| [AWS Voice and Chat Hotel Assistant](https://github.com/aws-samples/sample-voice-and-chat-hotel-assistant) | README describe voz con LiveKit/Nova Sonic, chat con Bedrock AgentCore, herramientas hoteleras, housekeeping, memoria y MCP. | MIT-0 | **Prioridad A:** usar como referencia de arquitectura conversacional y patrón MCP. Evaluar componentes de forma aislada. |
| [TourMind Hotel Booking AI](https://github.com/tourmind-com/Hotel-Booking-AI) | README y SKILL describen búsqueda, comparación de tarifas, disponibilidad, revalidación de precio, reserva, pago, consulta y cancelación mediante servicio remoto. | MIT | **Prioridad A:** integrar primero como skill/adaptador remoto, sin copiar ni asumir control de la plataforma de reservas. Requiere revisión de API, autenticación, términos y límites. |
| [Telnyx Hotel Demo](https://github.com/team-telnyx/telnyx-demo-hotel) | README describe recepcionista multilingüe por voz, chat, reservas de demostración, historial, back office, SMS/WhatsApp/email y backend Node. Los hoteles, precios y disponibilidad son ficticios. | MIT | **Prioridad B:** referencia para canales, telefonía, seguridad de sesiones, historial y back office. No usar sus datos ficticios como inventario real. |
| [Cycle Sync Guest Engagement AI](https://github.com/cycle-sync-ai/hotel-guest-engagement-ai-agent) | README breve describe mensajería WhatsApp/Instagram/Facebook con LLMs. No se verificó implementación suficiente. | No se observó licencia | **En cuarentena:** no copiar, redistribuir ni incorporar código hasta verificar licencia, autoría, dependencias y seguridad. Puede conservarse como referencia de mercado. |

**Advertencias:** la presencia de una licencia MIT/MIT-0 permite determinados usos sujetos a sus condiciones, pero no certifica seguridad, calidad, mantenimiento ni compatibilidad de dependencias. Revisar las licencias de dependencias y activos por separado. La estimación AWS publicada en su README (USD 342,01/mes para un escenario de referencia de 500 llamadas de voz y 500 conversaciones de chat) es orientativa, fechada en diciembre de 2025 y no constituye cotización actual.

## 3. Mapa de integración recomendado

```text
                 ONECLICK — ALL IN ONE CLICK
        Hoteles | Pizzas | Bebidas | Helados | Servicios
                            |
                Catálogo y experiencia unificada
                            |
                  CEUNIA INTER-IA Gateway
                            |
              Identidad / tenant / consentimiento
                            |
                   CEUNIA Ω Orchestrator
                 /          |           \
          Hospitality    Gastronomía    Otros verticales
             |               |                |
       Proveedores       Proveedores       Proveedores
       hotel / PMS       POS / delivery    APIs / comercios
             \               |                /
                 Adaptadores normalizados
                            |
                Metaobservación + CER
                            |
              Punto Albedrío + GUARDIÁN
                            |
        Confirmación humana según impacto/operación
```

### Responsabilidad por componente

- **ONECLICK:** interfaz y producto comercial multi categoría; presenta ofertas y coordina el recorrido del usuario desde una experiencia única.
- **CEUNIA Ω:** intención, contexto, selección de agente/proveedor, evaluación, límites, trazabilidad y aprendizaje.
- **CEUNIA Hospitality:** capacidades especializadas de hotelería expuestas como módulo consumible por ONECLICK y por otros canales autorizados.
- **AWS sample:** patrón de voz/chat y herramientas MCP; no es requisito adoptar toda su infraestructura AWS.
- **TourMind:** proveedor candidato para búsqueda y flujo de reserva/pago. Mantenerlo como servicio externo hasta evaluar API, términos, SLA, tratamiento de datos y portabilidad.
- **Telnyx:** canal de voz/mensajería y referencia de back office. Sustituible por otros proveedores.
- **PMS del hotel:** fuente de verdad para inventario, tarifas, huéspedes, estados y cargos. Ningún demo ni skill externo debe convertirse en fuente autoritativa sin integración contractual.
- **CER:** registrar eventos, correlación, versión de adaptador, decisiones, aprobaciones y hashes; minimizar datos personales.

## 4. Contrato mínimo común de adaptador

Cada adaptador debe exponer:

- `provider_id`, `adapter_version`, `tenant_id`, `environment`, `vertical_id` y `capabilities`.
- `capabilities()` y `healthcheck()` sin efectos secundarios.
- `authorize(scopes)` con privilegio mínimo y revocación.
- `search(request)` para descubrimiento de oferta/inventario.
- `quote(request)` para cotizar sin reservar.
- `execute(action, payload, idempotency_key)` solo tras autorización.
- `normalize_event(event)` con esquema CEUNIA versionado.
- `reconcile(external_reference)` para verificar el estado real después de una operación.
- `revoke()` para desconectar el proveedor.

Sobre de evento recomendado: `event_id`, `tenant_id`, `provider_id`, `adapter_version`, `vertical_id`, `event_type`, `occurred_at`, `correlation_id`, `idempotency_key`, `source_reference`, `payload_hash`, `sensitivity`, `approval_reference`, `schema_version`.

El catálogo ONECLICK normaliza atributos comunes (categoría, ubicación, disponibilidad, precio, moneda, condiciones, proveedor y vigencia) y conserva extensiones específicas de cada vertical. No se deben forzar los campos hoteleros sobre productos gastronómicos ni viceversa.

No guardar claves, tokens, datos completos de tarjetas ni información personal innecesaria en logs. Los secretos se gestionan fuera del repositorio.

## 5. Punto Albedrío y acciones transaccionales

Clasificar las operaciones por impacto:

1. **Lectura:** consultar servicios, horarios, políticas o disponibilidad.
2. **Cotización:** comparar tarifas y condiciones sin bloquear inventario.
3. **Preparación:** completar datos de pedido/reserva y presentar resumen.
4. **Compromiso:** reservar, ordenar, modificar, cancelar, cobrar o enviar comunicaciones externas.

Las acciones de compromiso requieren confirmación explícita del usuario o de un operador autorizado, autorización técnica válida, clave de idempotencia, límites de gasto y verificación posterior. Punto Albedrío recomienda continuar, esperar, pedir autorización o abstenerse; no concede permisos ni sustituye la confirmación humana.

No almacenar datos de tarjetas. Delegar el procesamiento de pago a un proveedor compatible y tokenizado. Separar la autorización de reserva/pedido de la autorización de pago.

## 6. Secuencia de implementación

### Fase 0 — Inventario y control
- Registrar repositorios, commits, licencias, dependencias, responsables y evidencia.
- Mantener los repositorios originales intactos.
- No integrar el candidato sin licencia verificada.
- Crear una matriz de riesgos y un SBOM para cualquier componente que se pretenda incorporar.

### Fase 1 — Adaptadores sin transacciones
- Prototipo de adaptador de conversación/voz con contrato CEUNIA.
- Adaptador de búsqueda y cotización de hoteles.
- Incorporar la categoría Hoteles al catálogo normalizado ONECLICK.
- Normalización de respuestas y eventos CER.
- Pruebas con datos sintéticos claramente etiquetados.

### Fase 2 — Sandbox transaccional
- Revalidación de tarifa y disponibilidad.
- Simulación de reserva, modificación y cancelación.
- Confirmación explícita, idempotencia y reconciliación.
- Pago únicamente en sandbox y con credenciales de prueba.

### Fase 3 — Piloto controlado
- Un establecimiento y un PMS autorizado.
- Un canal de voz y un canal escrito.
- Operación inicialmente supervisada, sin autonomía para cobros/cancelaciones.
- Medir resolución, exactitud, latencia p50/p95, costo por tarea, errores, escalamiento humano y trazabilidad.

### Fase 4 — Escalado reversible
- Incorporar proveedores y categorías adicionales solo cuando superen pruebas comunes.
- Activar límites por vertical, proveedor, tenant, canal y operación.
- Despliegue gradual, rollback y revocación probados.
- Revisar seguridad, privacidad, contratos y SLA antes de producción.

## 7. Pruebas de aceptación obligatorias

- No inventar disponibilidad, tarifas, impuestos, stock ni políticas.
- La tarifa/inventario final debe revalidarse antes de confirmar.
- La reserva o pedido no puede duplicarse ante reintentos.
- Una respuesta ambigua o un timeout no debe interpretarse como operación exitosa.
- Toda modificación, cancelación o pago exige autorización y confirmación apropiadas.
- Los datos de un proveedor/tenant nunca deben aparecer en otro.
- El historial debe permitir reconstruir intención, herramienta, proveedor, decisión, autorización y resultado.
- Un adaptador debe poder desactivarse sin interrumpir ONECLICK ni el núcleo CEUNIA.
- Los tests deben cubrir prompt injection, fuga de datos, abuso de herramientas, límites de gasto y fallos del proveedor.

## 8. Consolidación interna CEUNIA relacionada

- Mantener `CEUNIA-UNIFIED-SYSTEM` como fuente principal de verdad.
- Auditar `Ceunia.-Core` para extraer Router, Judge, Potercia/MetaPotercia y Memory solo si el código y las pruebas demuestran una implementación más madura o complementaria.
- Mantener `ceunia-riaas` como servicio separado hasta estabilizar contrato, pruebas y despliegue.
- Mantener `Ceunia` como laboratorio cuantitativo separado.
- Mantener `Ceunia_router` sin integración hasta recuperar y auditar sus archivos y licencia.
- ONECLICK consume capacidades de CEUNIA mediante contratos explícitos; no comparte automáticamente permisos, credenciales, contexto ni presupuestos entre verticales.

## 9. Criterios para aceptar una fusión o migración

Una migración solo se propone mediante PR cuando:
- la licencia y procedencia son compatibles y están documentadas;
- el componente tiene propósito único y límites claros;
- dependencias y vulnerabilidades fueron revisadas;
- existen pruebas reproducibles y CI satisfactorio;
- el contrato de adaptador está versionado;
- se preservan autores, avisos y referencias de origen;
- hay rollback y plan de mantenimiento;
- la integración fue aprobada por responsable autorizado.

## 10. Estado de esta propuesta

- [x] README y documentación de consolidación CEUNIA revisados.
- [x] README de los tres candidatos principales revisados.
- [x] Licencias MIT-0/MIT de AWS, TourMind y Telnyx verificadas en sus archivos LICENSE.
- [x] Limitación de licencia del candidato Cycle Sync identificada: no observada.
- [x] Modelo de producto ONECLICK All in One Click y relación con CEUNIA Hospitality incorporados en la arquitectura documental.
- [ ] Revisión completa de código, dependencias, tests y seguridad.
- [ ] Contratos y endpoints reales de TourMind/PMS confirmados.
- [ ] Adaptadores implementados y probados.
- [ ] Piloto sandbox aprobado.
- [ ] PR de integración de código aprobado.

**Conclusión:** ONECLICK es la experiencia comercial integral multi categoría. Hotelería se incorpora como una categoría más, habilitada por CEUNIA Hospitality y conectores reemplazables coordinados por INTER-IA. Comenzar por búsqueda/cotización y conversación; habilitar reservas y pagos únicamente después de validación contractual, técnica y transaccional. CEUNIA sigue siendo el plano de orquestación, gobierno y trazabilidad.
