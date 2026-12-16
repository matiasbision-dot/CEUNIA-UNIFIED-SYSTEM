# ONECLICK — Plan de optimización del producto y núcleo multi categoría

**Versión:** 1.0  
**Fecha:** 16 de diciembre de 2026  
**Estado:** especificación para implementación por etapas. No declara integraciones productivas.

## 1. Decisión de producto

ONECLICK significa **All in One Click**: un único punto de acceso para descubrir y acceder a proveedores y servicios de distintas categorías. ONECLICK no presta directamente cada servicio. Hoteles alojan, restaurantes preparan, comercios venden y transportistas trasladan. ONECLICK reduce la fricción para encontrar, comparar, elegir y continuar con el proveedor.

**Promesa:** expresar una necesidad una vez, recibir opciones comparables y continuar con el proveedor adecuado, con el mínimo esfuerzo y control claro de la persona.

- ONECLICK: experiencia de acceso y resolución comercial.
- CEUNIA Ω: inteligencia, memoria contextual autorizada, evaluación, metaobservación y trazabilidad.
- INTER-IA: coordinación de agentes, herramientas y proveedores.
- Proveedor: fuente de verdad de disponibilidad, precio final, condiciones y estado de cumplimiento.

## 2. Qué optimizar primero

La revisión de main encontró una demo web local en ONECLICK/index.html que no consulta proveedores ni backend, y un flujo Python en core/oneclick_flow.py orientado a preparar pedidos de productos de catálogo. El flujo ya exige cantidad, modalidad, destino confirmado para entrega, catálogo vigente, presupuesto opcional y propuesta revisable; no ejecuta el pedido. El contrato core/merchant_adapter.py exige confirmación, autorización externa e idempotencia antes de cualquier envío.

La brecha prioritaria no es agregar otra demo. Es **unificar la experiencia y los contratos entre categorías** sin perder los controles existentes.

## 3. Arquitectura objetivo

Persona → ONECLICK UI → Intent Gateway → Category Resolver → CEUNIA/INTER-IA → Provider Registry → Provider Adapter → Propuesta normalizada → Comparador → Confirmación → Proveedor.

Capas:
1. **UI universal:** texto primero; voz como alternativa; acceso móvil; una sola entrada.
2. **Intent Gateway:** clasifica necesidad, entidades, restricciones, urgencia y nivel de confianza.
3. **Category Resolver:** enruta a una categoría y a su esquema de datos, sin imponer preguntas de otra vertical.
4. **Context & Consent:** reutiliza solo datos autorizados, vigentes y necesarios; solicita ubicación/contacto solo cuando la operación lo requiere.
5. **Provider Registry:** descubre proveedores elegibles por categoría, cobertura, capacidades y estado de conexión.
6. **Provider Adapters:** conectores sustituibles que consultan fuente real y normalizan respuesta.
7. **Offer Normalizer & Comparator:** presenta ofertas comparables y separa precio, cargos, moneda, vigencia, condiciones y calidad de evidencia.
8. **Decision / Punto Albedrío:** recomienda continuar, aclarar, esperar o abstenerse. No concede permisos.
9. **Confirmation & Handoff:** confirma explícitamente y deriva/ejecuta únicamente mediante integración autorizada.
10. **Reconciliation & Learning:** verifica resultado con proveedor, registra eventos mínimos y mide calidad.

## 4. Modelo multi categoría

Toda categoría implementa un núcleo común y extensiones propias.

### Contrato común de solicitud
- request_id, category_id, intent_text, locale, timezone.
- location opcional con tipo (origen, destino, zona, coordenadas) y consentimiento asociado.
- constraints: presupuesto, fecha/hora, moneda, cantidad, preferencia explícita y requisitos.
- user_context_refs: referencias autorizadas, nunca una copia indiscriminada de memoria.
- created_at, expires_at, consent_scope.

### Contrato común de oferta
- offer_id, provider_id, category_id.
- title, description, price_amount, currency, fees, total_amount.
- availability_status, availability_observed_at, price_observed_at, valid_until.
- fulfillment_method, service_area, terms_ref, cancellation_terms.
- source_ref, confidence, capabilities, handoff_url.
- execution_mode: discovery_only, quote_only, handoff o transactional_authorized.

Los campos desconocidos permanecen desconocidos. No completar con estimaciones silenciosas ni tratar datos de demo como disponibilidad real.

### Extensiones de categoría

| Categoría | Datos específicos mínimos |
|---|---|
| Gastronomía / comida | artículos, variantes, cantidades, retiro/entrega, dirección, restricciones declaradas, tiempo estimado |
| Hoteles / alojamiento | destino, check-in/out, huéspedes, habitaciones, ocupación, políticas, impuestos/cargos |
| Transporte | origen, destino, horario, pasajeros, equipaje, clase y condiciones |
| Comercios | producto/SKU, variante, stock, retiro/entrega, envío |
| Bebidas / helados | productos, tamaños, cantidades, cadena de frío cuando aplique, retiro/entrega |
| Entradas / experiencias | evento, fecha, asistentes, sector, restricciones y política de devolución |
| Servicios | tarea, zona, ventana horaria, alcance, credenciales/requisitos y presupuesto |

No solicitar todos los campos al inicio. Preguntar solo por el dato que bloquea la siguiente acción.

## 5. Flujo de usuario óptimo

1. **Entrada:** la persona toca ONECLICK y escribe o dicta lo que necesita.
2. **Comprensión:** el sistema identifica categoría y datos ya presentes en la solicitud.
3. **Aclaración mínima:** formula una pregunta por vez solo si un dato es imprescindible.
4. **Descubrimiento:** consulta proveedores compatibles con la ubicación/fecha/condiciones autorizadas.
5. **Comparación:** muestra hasta tres opciones iniciales bien diferenciadas, con acceso a más resultados.
6. **Recomendación explicable:** destaca precio total, tiempo, condiciones y por qué aparece la opción.
7. **Elección:** la persona selecciona o pide alternativas.
8. **Confirmación:** antes de una acción con consecuencias se muestra proveedor, artículo/servicio, importe total, moneda, fecha, condiciones y política de cancelación.
9. **Handoff o ejecución:** se deriva al proveedor o se ejecuta mediante adaptador productivo autorizado.
10. **Verificación:** se confirma el estado con la fuente del proveedor. Un timeout no se presenta como éxito.
11. **Aprendizaje:** se registra resultado, latencia, incidencias y satisfacción con minimización de datos.

## 6. Ranking de ofertas

Primero aplicar **filtros duros**: categoría correcta, zona/cobertura, disponibilidad verificable, fecha, moneda compatible, presupuesto máximo y restricciones obligatorias.

Luego ordenar las ofertas elegibles con pesos configurables por contexto:
- costo total y cargos;
- tiempo/distancia o conveniencia;
- calidad/reputación con fuente y muestra;
- condiciones y flexibilidad;
- frescura y confiabilidad de la información;
- preferencias explícitas de la persona.

La recomendación no debe ocultar el precio ni imponer un ganador universal. Mostrar motivo de orden, datos faltantes y antigüedad de cada cotización. Nunca comparar importes de monedas distintas sin conversión autorizada, tasa identificada y timestamp.

## 7. Economía de datos y privacidad

La economía de datos de ONECLICK significa reducir fragmentación, repetición y recaptura, reutilizando información autorizada cuando sea necesaria.

Reglas:
- finalidad específica y consentimiento por alcance;
- minimización y retención limitada;
- separación por usuario, proveedor, categoría y operación;
- ubicación precisa solo cuando sea necesaria; ofrecer alternativa manual;
- no compartir la dirección con proveedores que no participen de la operación;
- no guardar datos completos de tarjetas; usar tokenización/proveedor de pagos;
- separar consentimiento para cotizar, reservar/pedir, pagar y recibir comunicaciones;
- revocación y borrado conforme a obligaciones aplicables;
- registro de accesos, transferencias y decisiones sin almacenar más contenido del necesario.

## 8. Límites de ejecución

Estados comunes:
RECEIVED → UNDERSTOOD → NEEDS_CLARIFICATION → SEARCHING → OFFERS_READY → SELECTED → AWAITING_CONFIRMATION → AUTHORIZED → SUBMITTED → CONFIRMED.

Estados alternativos:
NO_PROVIDER, NO_AVAILABILITY, QUOTE_EXPIRED, REQUIRES_PROVIDER_HANDOFF, FAILED, UNKNOWN_PENDING_RECONCILIATION, CANCELLED.

- Leer y descubrir no autoriza una compra.
- Cotizar no reserva ni bloquea stock.
- Seleccionar no confirma.
- Confirmar al usuario no reemplaza autorización técnica del proveedor.
- Reintentar una operación requiere idempotencia.
- Timeout ambiguo pasa a reconciliación, nunca a éxito supuesto.
- Punto Albedrío puede recomendar abstención o pedir confirmación, pero no concede permisos ni actúa como firma.

## 9. MVP recomendado

### Objetivo del primer piloto
Validar una sola ruta de extremo a extremo con un proveedor real autorizado, manteniendo el producto y los contratos preparados para múltiples categorías.

**Orden recomendado:**
1. Endurecer la capa común de intención, oferta, normalización, consentimiento y estados.
2. Elegir una categoría inicial según proveedor disponible y acceso legítimo a sandbox/API; no elegir por conveniencia del demo.
3. Empezar en modo lectura y cotización.
4. Hacer handoff al proveedor para el compromiso si no existe integración transaccional validada.
5. Incorporar transacción solo tras autorización, pruebas de idempotencia, conciliación y soporte de cancelación.

La demo local actual puede seguir mostrando la experiencia, pero debe etiquetar con claridad que los resultados son ilustrativos y no cotizaciones reales.

## 10. Métricas y umbrales de decisión

Registrar por cohorte y categoría:
- precisión de clasificación de intención;
- porcentaje de solicitudes resueltas sin aclaración innecesaria;
- tasa de ofertas válidas y frescas;
- tasa de clic/handoff y conversión confirmada;
- tiempo desde intención hasta oferta y hasta confirmación;
- precio total y diferencia entre cotización y cargo final;
- tasa de error, timeout y reconciliación;
- tasa de abandono por etapa;
- satisfacción y reclamos;
- costo de proveedor/IA por resolución completada;
- tasa de duplicación de datos y solicitudes de consentimiento;
- porcentaje de acciones bloqueadas correctamente por falta de autorización.

Antes del piloto se fijan línea base, denominadores y umbrales. No declarar éxito por cantidad de clics o por una demo.

## 11. Secuencia de implementación

| Etapa | Entrega | Criterio de salida |
|---|---|---|
| P0 | Contratos comunes + mapa de categorías + estados | Esquemas versionados y tests de contrato |
| P1 | Intent Gateway y aclaración mínima | Pruebas multi-intención y ambigüedad |
| P2 | Registry + adaptador de lectura/cotización | Sandbox o API real, fuente y vigencia visibles |
| P3 | Comparador y recomendación | Ranking explicable y sin mezcla de monedas |
| P4 | Handoff y reconciliación | Estados inciertos tratados correctamente |
| P5 | Transacción supervisada | Confirmación, scopes, idempotencia, límites y rollback |
| P6 | Segunda categoría | Reutiliza núcleo sin bifurcar el flujo común |

## 12. Backlog técnico inicial

- OC-01 Definir RequestEnvelope y OfferEnvelope versionados.
- OC-02 Definir CategoryCapability y esquema de extensiones.
- OC-03 Mapear core/catalog.py, core/oneclick_flow.py, core/merchant_adapter.py, core/consent.py, core/confirmation.py y core/execution.py contra contratos comunes; reutilizar antes de crear módulos.
- OC-04 Normalizar estados de operación y errores entre categorías.
- OC-05 Implementar provider registry con filtros de cobertura/capacidad/entorno.
- OC-06 Implementar comparador con filtros duros, monedas y frescura.
- OC-07 Mejorar UI: selector de categoría solo como fallback, texto/voz, resumen editable, estado visible y accesibilidad.
- OC-08 Instrumentar eventos y métricas con datos minimizados.
- OC-09 Crear pruebas adversariales: proveedor caído, precio vencido, moneda distinta, doble clic, timeout ambiguo, consentimiento revocado, oferta contradictoria y prompt injection.
- OC-10 Ejecutar piloto lectura/cotización y handoff antes de habilitar transacciones.

## 13. Criterio de producto

**Una entrada, múltiples categorías, contratos comunes, proveedores reemplazables y control de la persona.** La expansión de categorías debe aumentar cobertura sin multiplicar fricción, duplicar datos ni crear un flujo distinto por proveedor.

La meta no es que todo ocurra mágicamente con un clic. La meta es que la persona necesite hacer un solo esfuerzo de entrada y que ONECLICK coordine de forma clara, segura y verificable todo lo que viene después.
