# CEUNIA — Plan operativo de optimización y consolidación
**Versión:** 1.0  
**Fecha de corte:** 18 de diciembre de 2026  
**Repositorio:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Base verificada:** `683ebce7051765a5dec90c54334ac630a32f26f9` (`main`)  
**Estado:** propuesta operativa en rama aislada; no modifica `main`.

## 1. Decisión ejecutiva

La optimización no consiste en agregar más módulos. Consiste en convertir el trabajo ya acumulado en un núcleo demostrable, mantenible y vendible.

Se adopta una estrategia de **consolidación por contratos y evidencia**, con cuatro reglas:

1. El repositorio `CEUNIA-UNIFIED-SYSTEM` continúa como fuente canónica.
2. No se copian módulos que ya existen ni se fusionan ramas por volumen, novedad o afinidad conceptual.
3. Ninguna capacidad se comunica como conectada, validada o productiva sin evidencia específica de ese nivel.
4. `main` permanece protegido; cada cambio entra mediante PR, pruebas y revisión explícita.

**Objetivo de negocio:** conseguir un primer piloto pago de una resolución concreta, medir su utilidad frente a una línea base y convertir la entrega en un servicio repetible.

## 2. Estado observado al corte

| Área | Evidencia observada | Estado defendible | Próximo paso |
|---|---|---|---|
| Repositorio canónico | `main` en `683ebce7051765a5dec90c54334ac630a32f26f9`; rama protegida | Fuente principal activa | Mantener PR y revisión |
| CI reciente | Core tests, INTER-IA Universal Adapter, ONECLICK Voice MVP y Pages: ejecuciones recientes completadas con `success` sobre el HEAD indicado | Validación automatizada de esos workflows en ese commit | Conservar enlaces y revisar cada nuevo HEAD |
| ONECLICK | PR #182 y #183 fusionados | Demo voice-first y protocolo; sin catálogo vivo, pedido, pago ni cobro de USD 1 | Mantener vertical separada y no vender transacciones reales |
| Studio | Auditoría de publicación y código: registros locales, exportación JSON/CER y verificación SHA-256 | Prototipo local de un operador/dispositivo | Prueba externa móvil/desktop y guía de respaldo |
| MCP / INTER-IA | Runtime local y contratos/adaptadores presentes; harnesses de referencia | Base de interoperabilidad; no equivale a plano de control distribuido productivo | Unificar contrato de ejecución y probar un flujo real |
| Proveedores | Adaptador NVIDIA NIM en sandbox; telemetría PostHog opcional/desactivada | Contratos y adaptadores parciales; no hay conexión externa general demostrada | Un proveedor, un entorno de prueba, un caso y una autorización |
| CER | Hashes y cadenas locales/en memoria en los componentes descritos | Integridad de contenido registrado, no identidad, autoría, verdad ni tiempo confiable | Persistencia durable, recuperación, esquema versionado y verificación independiente |
| Comercial | Plan E-Audit y kit de piloto documentados | Oferta e hipótesis de precio; no hay ventas/precios validados acreditados | Entrevistas calificadas y piloto pago con alcance fijo |
| Investigación | Líneas ZEUNIA/INSECTA, orbital, MetaCode, agentes y experimentos en ramas/PR | Investigación y prototipos con madurez heterogénea | Mantenerlas en carriles separados del MVP |

### Cambios recientes relevantes

- PR #182 y #183 de ONECLICK están fusionados. La descripción de #183 limita expresamente el alcance a una demo: no hay proveedor vivo, catálogo, stock, precio, ETA, envío de pedido, pago ni cobro.
- PR #181 (ZEUNIA BIOGENESIS Ω + INSECTA Ω) continúa como borrador. Sus pruebas de CI tuvieron un fallo de infraestructura de red en `actions/checkout`; los controles posteriores quedaron omitidos. No tratarlo como validado ni fusionarlo hasta repetir el workflow.
- PR #155 contiene el kit comercial E-Audit, pero sus precios, demanda y contactos son hipótesis; requiere alineación con el posicionamiento corporativo/global y con el catálogo vigente.
- PR #143 alinea documentación de PostHog; no demuestra recepción de eventos externos.
- PR #154 registra roles lógicos de agentes; no crea procesos persistentes ni conecta agentes a conversaciones o proveedores.
- PR #177 es arquitectura/documentación e investigación; no cambia runtime.
- PR #178 es un blueprint de Command Center; no constituye una integración operativa.

## 3. Arquitectura de producto simplificada

Se congelan los siguientes nombres para evitar que documentación, demo y oferta comercial describan productos distintos:

- **CEUNIA E-Audit:** servicio comercial inicial, asistido y de alcance acotado.
- **Evolution Audit:** flujo técnico de observación, evaluación y comparación que soporta la entrega.
- **Evolution Record (CER):** registro estructurado de eventos, decisiones, resultados y evidencias, sujeto a permisos y minimización.
- **Evolution Engine:** núcleo que contextualiza, evalúa, recomienda y mide.
- **CEUNIA MCP Core:** capa de interoperabilidad; transporta solicitudes y resultados, no sustituye la lógica evolutiva.
- **Punto Albedrío:** gate consultivo entre recomendación y acción. No se autoasigna permisos.
- **Adaptadores:** conectores reemplazables para herramientas y proveedores, cada uno con contrato, scopes, presupuesto, idempotencia y confirmación.
- **ONECLICK:** vertical independiente de intención a resolución, con autorización y economía propias.

### Flujo mínimo objetivo

`Entrada autorizada → contexto → observación → evaluación → recomendación PA → aprobación humana cuando corresponda → acción acotada → resultado → CER → comparación → aprendizaje`

La primera versión puede operar asistida/manual donde la automatización todavía no exista. La interfaz debe distinguir qué ejecuta el software, qué realiza una persona y qué aporta el cliente.

## 4. Prioridades de ejecución

### P0 — Proteger la verdad operativa (inmediato)

1. Mantener `main` protegido y no fusionar automáticamente.
2. Tomar el HEAD y el estado de CI como fotografía por cada release.
3. Mantener una única matriz de capacidades: `designed`, `implemented-local`, `tested-local`, `externally-connected`, `pilot-verified`, `production`.
4. Repetir y revisar los controles omitidos/fallidos de PR #181 antes de considerar su integración.
5. Marcar claramente hashes locales como integridad de contenido, no como prueba de identidad, autoría o verdad.
6. No usar resultados históricos de benchmarks como evidencia vigente hasta recuperar artefactos, fijar entorno y reproducirlos.

**Salida:** registro de estado con commit, prueba, fecha, responsable, límites y enlace a evidencia.

### P1 — Cerrar un solo flujo E-Audit de extremo a extremo

1. Elegir un proceso real y no sensible, con un responsable y un objetivo medible.
2. Fijar baseline, muestra, período, métricas, criterios de aceptación y exclusiones antes de medir.
3. Capturar contexto, alternativas, evaluación, aprobación, acción y resultado.
4. Emitir CER exportable y verificar su cadena.
5. Comparar CEUNIA con baseline bajo condiciones equivalentes.
6. Preparar un informe inspeccionable por un tercero, incluyendo fallos y limitaciones.

**Salida:** un caso de estudio reproducible. No declarar mejora si la comparación no la demuestra.

### P2 — Resolver las dos brechas técnicas que bloquean escala

**A. Persistencia CER**
- Definir esquema versionado y validación estricta.
- Añadir almacenamiento durable con control de acceso, exportación y recuperación.
- Definir política de retención, borrado, minimización y separación por tenant.
- Probar alteración, duplicados, reordenamiento, reinicio, recuperación y concurrencia.
- Mantener la distinción entre hash, firma, identidad y sello de tiempo confiable.

**B. Contrato de ejecución de proveedores**
- Reconciliar la interfaz legacy `capabilities/estimate/invoke` con `healthcheck/execute/normalize_event/revoke`.
- Propagar tenant, proveedor, producto, propósito, dominio, entorno, scope, expiración, confirmación, presupuesto, idempotencia y correlación.
- Hacer que MCP invoque únicamente operaciones permitidas por el contrato grant-aware.
- Tratar timeout ambiguo como `UNKNOWN`; reconciliar antes de reintentar.
- Comenzar con un adaptador de solo lectura o sandbox, sin habilitar gasto productivo.

**Salida:** un contrato único con pruebas positivas, negativas y de no regresión.

### P3 — Convertir el piloto en ingreso verificable

1. Usar el kit E-Audit existente como base, no crear otra oferta paralela.
2. Vender Discovery/Pilot con alcance, muestra, calendario, precio, moneda, impuestos y criterios de aceptación por escrito.
3. Cobrar por trabajo y resultado acordado, no por promesas de automatización futura.
4. Registrar por separado propuesta, contrato, factura, cobro, costos directos, horas y aceptación.
5. Ofrecer seguimiento recurrente solo si el piloto acredita utilidad.

**Métrica norte:** ingresos efectivamente cobrados por pilotos aceptados y continuidad, con margen de contribución positivo y evidencia de resultado.

Los precios del plan comercial son hipótesis; no son tarifas validadas ni deben publicarse como hechos.

### P4 — Escalar solo después de evidencia

- Multiusuario, backend, API pública y suscripción.
- Conectores adicionales y orquestación multi-proveedor.
- Observabilidad externa y métricas de uso con privacidad por diseño.
- Certificación o verificación independiente cuando exista un estándar y un evaluador competente.
- Verticales especializadas, manteniendo ONECLICK fuera del núcleo E-Audit.

## 5. Cartera de PR: orden de tratamiento

| PR | Tratamiento recomendado | Motivo |
|---|---|---|
| #155 | Revisar primero como candidato comercial | El kit de piloto puede acelerar entrevistas y ventas; alinear con el plan corporativo y validar hipótesis |
| #143 | Revisar junto con #93 y el kernel de observabilidad | Evitar duplicación documental; no activar telemetría por el mero merge |
| #154 | Mantener en draft hasta probar utilidad operativa | El registro lógico no equivale a agentes desplegados |
| #178 | Mantener como blueprint; implementar solo un caso | Evitar construir un Command Center antes del flujo E-Audit |
| #181 | Repetir CI y revisión científica/técnica separada | Fallo de infraestructura y ensayos físicos no ejecutados |
| #177 | Mantener en carril de investigación | No bloquea MVP ni demuestra runtime |
| #180 | Revisar como expediente de proveniencia separado | No mezclar genealogía documental con producto comercial |
| #140 / #141 | Resolver duplicidad antes de integrar | Dos propuestas NEOLEX con posible solapamiento |
| #144 | Mantener como experimento reproducible | Scheduler lógico no equivale a 10.000 agentes reales |
| #121 | Mantener preparado/no emitido | El manifiesto no equivale a transacción en blockchain |
| #59 | Convertir en cambios pequeños solo si la CI actual lo justifica | Evitar reestructurar workflows sin evidencia de necesidad |

La lista es una priorización inicial, no una aprobación ni rechazo de los PR. Cada decisión final requiere inspeccionar diff, base, CI, dependencias y procedencia.

## 6. Tablero mínimo de métricas

| Dimensión | Métrica | Regla |
|---|---|---|
| Calidad | tasa de éxito / error / contradicción | Definir rúbrica y muestra antes de ejecutar |
| Eficiencia | tiempo por tarea y retrabajo | Comparar misma tarea y condiciones |
| Economía | costo directo por resultado aceptado | Incluir inferencia, herramientas y trabajo humano |
| Riesgo | fallos críticos, escalaciones y abstenciones | No ocultar eventos negativos |
| Trazabilidad | eventos completos / eventos esperados | Medir faltantes y verificabilidad |
| Gobernanza | acciones con grant y aprobación válidos | Toda escritura externa debe tener alcance explícito |
| Comercial | propuestas, aceptación, cobros y margen | No confundir pipeline con ingresos |
| Producto | activación, repetición y retención | Medir solo con consentimiento y datos minimizados |

No se fijan umbrales arbitrarios. Los umbrales se acuerdan por caso de uso y se registran antes de la prueba para evitar mover la meta después de ver el resultado.

## 7. Definición de terminado del MVP

El MVP solo se considera aceptado cuando un tercero puede:

1. identificar el proceso, su baseline y sus límites;
2. inspeccionar una ejecución CEUNIA y sus alternativas;
3. distinguir recomendación, aprobación y acción;
4. exportar y verificar el CER;
5. reproducir la comparación o revisar sus datos;
6. identificar errores, incertidumbres y limitaciones;
7. confirmar que ninguna acción externa se ejecutó sin autorización;
8. comprobar qué partes fueron automáticas y cuáles asistidas por una persona.

## 8. Lo que deliberadamente no se hará ahora

- No modificar ni fusionar directamente en `main`.
- No fusionar todas las ramas abiertas en bloque.
- No activar pagos, compras, reservas ni operaciones externas.
- No habilitar proveedores productivos ni gastar créditos sin autorización específica.
- No convertir hipótesis de conciencia, materiales biohíbridos o benchmarks exploratorios en afirmaciones comerciales.
- No desarrollar XR, tokenización o blockchain como requisito del MVP.
- No crear otra oferta comercial que compita con E-Audit.
- No priorizar un agente registry o Command Center por encima del flujo real de auditoría.

## 9. Próxima secuencia de trabajo

1. Revisar diffs y CI de PR #155, #143 y #181.
2. Elegir un proceso piloto y preparar la ficha de baseline.
3. Inspeccionar los contratos actuales de CER, memoria y proveedor para diseñar la integración mínima.
4. Crear cambios de código pequeños en ramas aisladas, cada uno con pruebas.
5. Repetir la prueba de extremo a extremo y actualizar este registro con evidencia.
6. Preparar la propuesta comercial final a partir del alcance realmente ejecutable.

**Principio rector:** CEUNIA evoluciona cuando mejora una capacidad demostrable, conserva la evidencia del cambio y mantiene el albedrío humano sobre las acciones con consecuencias.
