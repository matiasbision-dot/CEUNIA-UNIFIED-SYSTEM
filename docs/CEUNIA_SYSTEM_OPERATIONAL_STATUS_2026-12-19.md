# CEUNIA | Estado operativo y registro de decisiones

**Corte:** 19 de diciembre de 2026  
**Rama canónica:** `main`  
**Commit base de la fotografía:** `9053739b2a39cce0c8e0073f2f26df9c7457720a`  
**Reconciliado posteriormente hasta:** `709c229fb082f2c3f0458a6fc4f37f4eac8fc282`  
**Propósito:** separar estado observable, evidencia automatizada, hipótesis y acciones pendientes.

> Este documento es una fotografía del repositorio en el commit indicado. Los estados de PR y CI pueden cambiar después del corte. Antes de tomar una decisión, consultar el enlace del PR y los checks del HEAD actual.

## 1. Resumen ejecutivo

CEUNIA tiene un repositorio público con arquitectura, módulos experimentales, prototipos, workflows y documentación de investigación y producto. El principal riesgo de gestión no es falta de ideas: es la fragmentación entre ramas, documentación y estados de madurez.

La prioridad operativa es convertir el volumen existente en pocas capacidades demostrables, con contratos coherentes y evidencia reproducible. No se debe confundir:

- documentación con implementación;
- implementación local con integración externa;
- pruebas automatizadas con validación en condiciones reales;
- hash de integridad con autoría, identidad o fecha confiable;
- propuesta comercial con cliente, contrato o ingreso;
- merge de código con aceptación de un socio.

## 2. Fotografía de main

| Elemento | Estado observado |
|---|---|
| Commit inspeccionado | `9053739b2a39cce0c8e0073f2f26df9c7457720a` |
| Rutas en árbol Git | 340 |
| README | Guía de entrada y navegación |
| Índice documental | `docs/INDEX.md`, con clasificación por área y madurez |
| CI | Workflows para core, INTER-IA, MCP, conectores, PostHog, calidad y Pages |
| Publicación | Workflow GitHub Pages configurado para ONECLICK en raíz y Studio bajo `/studio`; verificar siempre la última ejecución y URL pública |
| Producto demostrable | Studio/Evolution Audit es prototipo local; revisar limitaciones de persistencia antes de cualquier dato real |
| ONECLICK | Vertical separada; demo no equivale a transacción comercial ni pago operativo |

El árbol Git contiene 340 rutas en este corte. Ese número no mide madurez ni valor de producto.

## 3. Integraciones recientes ya incorporadas

| PR | Estado | Qué quedó incorporado | Qué NO demuestra |
|---|---|---|---|
| #194 | Fusionado | Plan global de integración Ω1 y reorganización de README, con archivo histórico preservado | No prueba conectores productivos ni ejecución externa |
| #197 | Fusionado | Manuscrito preliminar de investigación para revisión editorial | No es envío ni aceptación de una revista |
| #198 | Fusionado | Kit técnico exploratorio para Aethryx | No constituye acuerdo, integración ni respaldo de Aethryx |
| #199 | Fusionado | Índice documental navegable, 78 enlaces, verificación de rutas internas | No valida por sí solo el contenido científico o técnico de cada documento |
| #201 | Fusionado | NEOLEX Ω 0.2: validación estricta, evidencia para estados no experimentales, hash completo de registro y pruebas de regresión; 7/7 checks exitosos | No valida novedad histórica, aceptación lexicográfica ni generatividad científica |

## 4. PR abiertos relevantes: tratamiento recomendado

Los siguientes estados fueron observados al corte. Todos requieren volver a consultar el HEAD y sus checks antes de fusionar.

| PR | Área | Evidencia observada | Tratamiento |
|---|---|---|---|
| #184 | Plan operativo, oferta E-Audit, playbook Ω15→64, ATICMA y prospección local | Cinco documentos añadidos; siete checks de CI exitosos en el HEAD inspeccionado; rama basada en un commit anterior de main | Candidato a consolidación documental, pero no fusionar en bloque. Dos documentos se solapan con la oferta y prospección Studio ya presentes en main; reconciliar nombres, alcance y precios antes de elegir una versión canónica. Actualizar la base y corregir la fotografía histórica |
| #155 | Kit comercial y prospección | Dos documentos nuevos; seis checks de CI exitosos en el HEAD inspeccionado; base antigua | Comparar con la oferta E-Audit y la prospección ya presentes en main para evitar duplicación |
| #143 | PostHog / documentación de integración | Cambios en README y `INTEGRATION-READINESS-KERNEL.md`; checks de CI exitosos | Integrar solo después de revisar el solapamiento con PR #93 y el estado actual del adaptador |
| #181 | ZEUNIA BIOGENESIS / INSECTA / meta-materiales | Código, página Studio, protocolo y pruebas del analizador; regresiones del analizador y controles listados exitosos; deploy aparece como `skipped` | Mantener en carril experimental. No afirmar ensayos físicos ni validación material; la CI solo valida el código cubierto |
| #140 y #141 | NEOLEX v0.1 | Los tres archivos añadidos tenían blobs SHA idénticos en ambas ramas | #141 se cerró como duplicado y #140 se cerró como reemplazado por #201 v0.2, sin pérdida de historial |

### Distancia de las ramas respecto de main

La comparación posterior contra el HEAD actual inspeccionado (`9053739b2a39cce0c8e0073f2f26df9c7457720a`) muestra que las ramas de los PR no están actualizadas:

| PR | Commits adelante | Commits detrás | Consecuencia |
|---|---:|---:|---|
| #184 | 5 | 21 | Reconciliar antes de considerar merge |
| #155 | 2 | 79 | No fusionar con checks históricos; reconstruir sobre main |
| #143 | 2 | 82 | Revisar el README y el kernel de integración sobre main |
| #181 | 12 | 45 | Revisión completa de cambios y CI desde la base actual |
| #140 | 3 | 86 | Revalidar la implementación NEOLEX en main actual |

Estos valores son una comparación de commits en el momento del corte, no una estimación de conflictos. El dato `behind_by` indica divergencia histórica, no que todos esos commits sean cambios incompatibles.

### Solapamientos comerciales detectados

La comparación de los documentos de #184 y #155 con los documentos actuales de `main` muestra tres líneas distintas que deben mantenerse diferenciadas, pero con una sola oferta canónica por línea:

- **Studio / Evolution Audit:** `CEUNIA_STUDIO_PILOT_OFFER_V1.md` propone un piloto asistido de 10 días hábiles y un precio de validación de USD 250; `CEUNIA_EVOLUTION_AUDIT_PILOT_OFFER.md` propone 1 a 2 semanas, cotización según alcance y una metodología más explícita de baseline y métrica primaria. No publicar ambas como ofertas independientes sin decidir cuál es la oferta principal y qué papel tiene Studio como interfaz.
- **Prospección local:** `CEUNIA_MDP_PILOT_PROSPECTING_V1.md`, el documento de prospección de #155 y `CEUNIA_MDP_PILOT_PROSPECTING.md` contienen listas y canales distintos. Consolidar en un solo registro con fuente, tipo de oportunidad, estado de verificación y fecha de última comprobación. No contactar a ninguna entidad sin autorización.
- **Coherence:** el kit de #155 se centra en consistencia documental y procesos de decisión; Evolution Audit se centra en evaluar un proceso asistido por IA contra un baseline y conservar evidencia. Pueden ser ofertas relacionadas, pero no son la misma promesa comercial. Mantener alcance, entregables y métricas separados.

### Regla para PR envejecidos

Una rama que se creó sobre un commit antiguo no debe fusionarse solo porque sus checks históricos están verdes. Primero:

1. actualizar o retargetear la base;
2. revisar conflictos y cambios nuevos de main;
3. ejecutar los workflows sobre el HEAD final;
4. inspeccionar el diff completo;
5. registrar qué evidencia respalda la capacidad incorporada.

## 5. Orden de prioridades

### P0. Integridad y control del repositorio
- Mantener `main` protegido y los cambios por PR.
- Conservar commit SHA y resultado de CI para cada decisión.
- Actualizar el índice documental cuando se agreguen o renombren documentos.
- Evitar ramas y documentos paralelos para una misma capacidad.

### P1. Un piloto Evolution Audit acotado
- Un proceso repetible, de bajo riesgo y no sensible.
- Baseline, muestra y métrica primaria fijados antes de medir.
- Revisión humana y sin acciones externas.
- Informe reproducible con resultados negativos y límites.
- No usar datos confidenciales mientras el prototipo siga siendo local y sin backend/autenticación/sincronización.

### P2. Cerrar dos brechas técnicas
**CER:** esquema versionado, almacenamiento durable, recuperación, control de acceso, retención y pruebas de manipulación/concurrencia.  
**Adaptadores:** un contrato único que propague scopes, entorno, presupuesto, idempotencia, correlación, expiración, aprobación y revocación. Un timeout ambiguo debe quedar como `UNKNOWN` hasta reconciliarse.

### P3. Comercialización con evidencia
- Usar una sola oferta de entrada: CEUNIA Evolution Audit.
- Cotizar después de definir muestra, alcance, horas y entregables.
- Separar prospectos, reuniones, propuestas, contratos, facturas, cobros y margen.
- No publicar precios como validados hasta tener costos reales de entrega.

### P4. Investigación y expansión
Mantener Ω15→64, meta-materiales, BIOGENESIS, INSECTA, MetaCode, agentes y geometrías en carriles experimentales independientes. Solo promover una hipótesis cuando exista protocolo preregistrado, baselines adecuados, prueba independiente y replicación.

## 6. Matriz de madurez obligatoria

Usar una etiqueta por capacidad, no una etiqueta global para todo CEUNIA:

1. `designed`: existe especificación.
2. `implemented-local`: existe implementación ejecutable local.
3. `tested-local`: las pruebas definidas pasan en el entorno declarado.
4. `externally-connected`: conexión externa comprobada con evidencia.
5. `pilot-verified`: caso piloto ejecutado bajo protocolo y revisado.
6. `production`: operación productiva con seguridad, soporte, monitoreo y responsables.

Una capacidad puede avanzar o retroceder de estado si cambia su evidencia. No hereda el estado de otro módulo.

## 7. Punto Albedrío aplicado a la gestión del repositorio

Antes de cada acción con consecuencias se registra una disposición:

- **Proceed:** el cambio es local, reversible y pasa sus controles.
- **Revise:** falta corregir documentación, contratos o pruebas.
- **Wait:** depende de CI, revisión o evidencia todavía pendiente.
- **Human review:** requiere una decisión del fundador, cliente o responsable.
- **Abstain:** el cambio excede permisos, seguridad o evidencia disponible.

PA es un checkpoint de evaluación y recomendación. No concede permisos, no suplanta la aprobación humana y no ejecuta por sí mismo acciones externas.

## 8. Decisiones de este corte

- Se fusionó el índice documental #199 después de comprobar sus 78 enlaces y los controles automatizados del HEAD.
- Se conserva #184 como candidato documental, pero no se fusiona desde una base envejecida sin actualización.
- Se cerró #141 como duplicado exacto de #140 y luego #140 como reemplazado por NEOLEX Ω 0.2 en #201.
- PR #201 quedó fusionado en `709c229fb082f2c3f0458a6fc4f37f4eac8fc282` con 7/7 checks exitosos.
- Se mantiene #181 como investigación experimental, no como producto o material validado.
- No se activan proveedores, pagos, transacciones, telemetría externa ni acciones de terceros en este trabajo.

## 9. Próxima secuencia

1. Actualizar la base de #184 y reconciliar el estado de los cinco documentos con main.
2. Comparar #155 con la oferta y prospección vigentes antes de integrar.
3. Resolver el solapamiento #140/#141.
4. Revisar el adaptador PostHog con #93 y #143 como una sola unidad.
5. Preparar la ficha de piloto E-Audit y la puerta técnica del Studio.
6. Ejecutar un piloto solo con autorización, alcance y datos adecuados.

**Principio rector:** cada avance de CEUNIA debe aumentar una capacidad demostrable, conservar su procedencia y mantener el albedrío humano sobre las acciones con consecuencias.


## 10. Actualización posterior a la fotografía base

Después de generar la fotografía inicial en `9053739b2a39cce0c8e0073f2f26df9c7457720a`, se integró NEOLEX Ω 0.2 mediante PR #201 sobre una rama actualizada. El merge commit es `709c229fb082f2c3f0458a6fc4f37f4eac8fc282`; los siete controles de GitHub Actions terminaron exitosos. Los PR #140 y #141 quedaron cerrados, uno por reemplazo técnico y el otro por duplicación exacta. La fotografía inicial se conserva como corte histórico; esta sección registra la evolución posterior.


## 11. Actualizaciones posteriores del sistema

### Consolidación documental
- **PR #202** fusionado en `3e055bbe95da479efd400b15e28d7aacb242eddf`: registro operacional y de decisiones incorporado.
- **PR #203** fusionado en `6c0e92a7a5e84aff514e5ec41e69379450ddeb48`: brief institucional ATICMA y playbook de ejecución E-Audit / Ω15→64 incorporados, con límites de ejecución explícitos.
- **PR #184** cerrado después de trasladar los documentos no duplicados a #202/#203. Las ofertas y listas de prospección superpuestas quedaron fuera de main para evitar dos fuentes comerciales competidoras.
- **PR #155** y **#143** quedaron en draft para revisión sobre una base actualizada. **PR #140** fue reemplazado por NEOLEX v0.2; **#141** fue cerrado como duplicado exacto.

### Optimización de CI
- **PR #204** fusionado en `3a058814790d89cb26534f34eb41915ecfb7fd34`.
- Se separaron las pruebas esenciales de los tres benchmarks sintéticos pesados.
- Los benchmarks ahora se ejecutan en un workflow dedicado, con filtros por cambios de código/experimentos/dependencias y despacho manual.
- En la ejecución de validación del PR #204 terminaron exitosamente 10/10 checks: siete checks principales y tres jobs de benchmark independientes.
- Los tres artefactos JSON esperados fueron generados y verificados presentes: PACR v0.4, Omega10 y meta-learning ablations.
- El ahorro de tiempo todavía no está cuantificado. Se medirá en PRs documentales posteriores; no se atribuye un porcentaje sin medición.

### Regla de aprendizaje
La separación de CI cambia la política de ejecución, no el rigor: pruebas esenciales en cada PR; benchmarks costosos cuando cambia código relevante o por solicitud manual; artefactos conservados para inspección y reproducción.


## 12. Triage del backlog de pull requests

**Corte del backlog:** 19 de diciembre de 2026, después de la consolidación y la optimización de CI.

- PR abiertos observados: **88**.
- PR en draft: **88**.
- PR listos para revisión/merge: **0**.

Los PR que estaban listos para revisión se convirtieron a draft cuando la comparación mostró ramas muy divergentes respecto de main. Esto es una medida preventiva y reversible, no un rechazo de su contenido.

### PR convertidos a draft por divergencia

| PR | Área | Commits detrás de main al momento de la comparación | Próximo paso |
|---|---|---:|---|
| #180 | Expediente histórico y proveniencia | 64 | Revalidar fuentes y mantener separado de producto |
| #121 | Anclaje CER / Ethereum | 124 | Revisar implementación, costes, claves y evidencia de emisión antes de reactivar |
| #93 | Observabilidad PostHog | 140 | Reconciliar con #143 y el adaptador actual |
| #90 | Convergence Kernel / UMC-Ω3 / Metalquimia | 140 | Revisar diff completo y separar módulos ya integrados |
| #89 | Documento maestro del ecosistema | 140 | Comparar con #90 y los documentos maestros vigentes |
| #67 | Persistencia local de Studio | 143 | Prioridad técnica alta, pero portar sobre main actual y repetir pruebas |
| #69 | Integration Hub Ω | 143 | Revisar junto con contratos y registro de integraciones actuales |
| #6 | Runtime de 99 tríadas | 280 | No integrar sin actualización completa y evaluación de alcance |
| #1 | Trust Hub v0.1 | 282 | Revisar modelo de confianza, datos y límites actuales |
| #5 | Corrección de leakage en Untitled130 | 280 | Recuperar experimento, reproducir y verificar el benchmark vigente |
| #4 | Escalado y routing | 280 | Revisar evidencia y compatibilidad con arquitectura actual |
| #3 | Validador basado en evidencia v2 | 280 | Portar solo después de comparar con gates y validadores actuales |

Los valores `behind_by` son una fotografía de divergencia de commits; no equivalen a conflictos ni invalidan automáticamente el contenido. Sí indican que los checks históricos no bastan para aprobar un merge.

### Agrupaciones que requieren consolidación

- **PostHog:** #93 y #143 deben tratarse como una única línea de observabilidad y documentación.
- **Arquitectura global:** #89 y #90 contienen áreas de solapamiento y grandes divergencias; no fusionar ambos en bloque.
- **Studio / persistencia:** #67 debe revisarse contra el comportamiento real de Studio y los límites de almacenamiento local.
- **Confianza / anclaje:** #1 y #121 requieren distinguir especificación, implementación local, emisión externa y verificación independiente.
- **Validación experimental:** #3, #4, #5 y #6 necesitan recuperación de evidencia y pruebas sobre main actual antes de cualquier decisión.

### Gate para volver a marcar un PR como listo

1. Base actualizada sobre main vigente.
2. Diff inspeccionado y solapamientos resueltos.
3. Tests y workflows ejecutados sobre el HEAD final.
4. Artefactos de benchmark disponibles cuando corresponda.
5. Estado de madurez explícito: diseño, implementación local, test local, conexión externa, piloto o producción.
6. Revisión de seguridad y de acciones externas.
7. Descripción del PR actualizada con resultados y límites.

La conversión a draft no borra ni descarta código. El objetivo es que el estado "listo" signifique realmente listo.
