# CEUNIA Ω — Auditoría resolutiva del repositorio
**Corte:** 2026-12-10  
**Repositorio:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Base inspeccionada:** `main` en `5238a399f2822ccea2820a430eeefbb87aedf9a0`  
**Alcance:** nueve PR experimentales recientes (#41, #43–#50), sus estados, CI, artefactos disponibles y límites de evidencia.  
**Naturaleza:** auditoría documental y de ejecución de CI; no es auditoría de seguridad, validación independiente ni prueba de producción.

## 1. Dictamen ejecutivo

CEUNIA tiene líneas de investigación activas y una base de pruebas automatizadas. El problema inmediato no es falta de ideas: es convertir los resultados en decisiones trazables y evitar que ramas paralelas queden abiertas sin una resolución explícita.

Hallazgos principales:

1. Los nueve PR incluidos están en borrador, abiertos y sin fusionar; todos apuntan a `main`. No se detectó modificación de `main` durante esta auditoría.
2. Ocho líneas tienen al menos una ejecución CI exitosa en el SHA auditado antes de esta actualización; PR #48 tuvo una ejecución cancelada durante el benchmark extenso.
3. PR #48 contiene una optimización de ejecución en dos commits nuevos: limitar el historial pasado al predictor a las últimas 24 observaciones, que son las únicas utilizadas por sus cálculos. Se añadió una prueba de equivalencia exacta entre historial completo y ventana de 24. El nuevo SHA es `be8ca6ad21be3a677771edfbce8bc21e88e07c39`; todavía no se observó una ejecución CI asociada a ese SHA al cerrar este informe.
4. Los resultados de Potercia/MetaPotercia son sintéticos. La señal más consistente del análisis previo de 64 semillas fue MetaPotercia sola; Potercia sola no mostró mejora clara y la combinación no superó el criterio corregido de confirmación. No se recomienda integración productiva.
5. PR #50 tiene CI exitoso y artefactos reproducibles, pero la equivalencia de tareas humanas sigue sin validar y no se han recogido datos de participantes.
6. PR #49 tiene pruebas y artefacto sintético exitosos. Esto valida la ejecución del prototipo y su reporte, no la superioridad real de Punto Albedrío.

**Decisión general:** mantener las líneas como investigación aislada; resolver primero la reproducibilidad y la interpretación de #48; no fusionar ni desplegar por el solo hecho de que CI esté verde.

## 2. Criterio CEUNIA para reconocer éxito y evidencia

La auditoría adopta dos registros complementarios:

- **Éxito direccional:** CEUNIA reconoce como valioso avanzar hacia sus premisas: Vida, Conciencia, Libertad, Amor, Sabiduría, Belleza, Armonía y Alegría. La orientación elegida no necesita una prueba experimental para tener sentido dentro del marco de valores.
- **Éxito por capacidades:** cuando se afirma que una capacidad concreta ya existe o mejoró, se documenta su implementación, alcance, método de medición, resultado y limitaciones.

No se mezclan ambos registros. La dirección expresa hacia dónde evoluciona CEUNIA; la evidencia establece qué capacidad se adquirió y bajo qué condiciones. Las métricas acompañan la evolución, no sustituyen sus premisas ni se convierten en un ranking único.

## 3. Estado de PR y decisiones

| PR | Línea | CI observado | Evidencia disponible | Decisión resolutiva |
|---|---|---|---|---|
| #41 | Corrección causal del benchmark Untitled130 | Éxito, run 48432732769 | Benchmark sintético corregido. Core mostró una mejora pequeña; CEUNIA_TOTAL quedó ligeramente peor que baseline. Los intervalos se solapan. | Conservar como corrección metodológica. No afirmar superioridad ni integrar por rendimiento. |
| #43 | Protocolo Potercia v2 | Éxito, run 48433846961 | Protocolo y criterios; sin resultado empírico propio. | Mantener como especificación; su resolución depende de #44/#45/#48. |
| #44 | Implementación Potercia v2 | Éxito, run 48434381161 | Experimento sintético de 32 semillas. La combinación mostró señal exploratoria pequeña; la corrección por comparaciones múltiples no confirmó superioridad. | No integrar en producción. Mantener como resultado exploratorio y conservar límites. |
| #45 | Replicación independiente Potercia v2 | Éxito, run 48453126846 | Replicación sintética en semillas 32–63; análisis conjunto de 64 semillas. MetaPotercia sola fue la señal más consistente; Potercia sola no mostró mejora clara; combinación quedó en el límite y no confirmó. | Priorizar MetaPotercia para una nueva prueba, no para producción. Potercia queda sin respaldo suficiente. |
| #46 | NEOHÉNESIS humano–IA | Éxito, run 48444603183 | Código, protocolo, banco de tareas y fixtures sintéticos. No hay datos humanos. | No declarar mejora de integración. Antes del piloto: equivalencia de tareas, potencia muestral, consentimiento y revisión ciega. |
| #47 | Metaaprendizaje Evolutivo Ω | Éxito, run 48453200276 | Benchmark sintético determinista con separación de selección y holdout. | Conservar como protocolo y prueba de comportamiento; no afirmar transferencia real. |
| #48 | MetaPotercia v2 cross-generator | Cancelado, run 48545516420 | Las pruebas unitarias terminaron bien; el paso del benchmark se canceló y los pasos posteriores se omitieron. No hay resultado confirmatorio de esa ejecución. Optimización de ventana agregada en SHA `be8ca6a`; CI de ese SHA pendiente de observación. | P0: verificar la equivalencia de ventana, ejecutar CI completo en el nuevo SHA, guardar el reporte y revisar el holdout. |
| #49 | LIBÉLULA Ω11 + Punto Albedrío | Éxito, runs 48491517426 y 48491517435 | Benchmark emparejado sintético, tests y artefacto `libelula-omega11-synthetic-report`. Digest publicado por Actions: `a4b1f18148b38b4df4d25cd6a8bdb7d1cb4dc899eb6fc44d338cb78f44d10ac6`. | Mantener experimental. Revisar distribución de escenarios, etiqueta de referencia y costes de espera antes de diseñar validación externa. |
| #50 | NEOGÉNESIS continua + Punto Albedrío | Éxito, run 48595860995 | Suite core, replay determinista y artefactos subidos. Runtime append-only con hash chain y decisiones PA no ejecutoras. | Mantener aislado. Próximo bloqueo: equivalencia de tareas v1.1 y preparación ética/metodológica; no reclutar ni atribuir beneficio humano todavía. |

**Lectura de CI:** un resultado `success` indica que los pasos ejecutados en ese commit terminaron correctamente. No equivale a validez científica, auditoría independiente, seguridad integral ni eficacia en producción.

## 4. Hallazgos técnicos que requieren resolución

### 4.1 PR #48: coste de cómputo y estado del benchmark

La función de predicción usa como máximo las últimas 24 observaciones: medias de 4/8/16, EMA de 24, tendencia de 12 y término estacional de 13. Sin embargo, el benchmark le pasaba `y[:t]`, copiando un prefijo creciente en cada paso.

Se reemplazó por `y[max(0, t - 24):t]` en los dos puntos de predicción y se agregó una prueba que compara exactamente ambas salidas para historiales de longitud 1 a 199.

**Invariante que debe preservarse:** la optimización no cambia datos disponibles, predicciones, selección de candidato, métricas ni protocolo. Solo evita copiar observaciones que el predictor no consulta.

**Pendiente de cierre:** CI del nuevo SHA, benchmark completo dos veces, igualdad byte a byte del reporte y revisión de resultados por familia. Si vuelve a exceder el tiempo disponible, separar el benchmark pesado del workflow core, sin reducir silenciosamente semillas ni cambiar el protocolo.

### 4.2 Ventanas temporales del experimento MetaPotercia

El código declara `TRAIN_END=360` y `VALIDATION_END=520`, mientras el proceso adapta historiales online durante toda la trayectoria previa al OOS y también después de cada predicción OOS. No hay una fase de ajuste de hiperparámetros en validación. El informe debe describir esto como evaluación prequential/online con límites temporales reportados, no como entrenamiento estático seguido de validación convencional. Mantener explícito que cada predicción se congela antes de revelar el objetivo y actualizar la historia.

### 4.3 PR #50: equivalencia de tareas

El propio trabajo identificó que el banco v1.0 tenía demandas desiguales y creó v1.1. El analizador ahora exige precisión suficiente y evita que un mismo revisor puntúe ambas variantes de un par. Aun así, el banco v1.1 no está validado empíricamente. El estado correcto es **pendiente de piloto de equivalencia**, no listo para estudio confirmatorio.

### 4.4 PR #49: interpretación del benchmark

El generador crea escenarios y etiquetas de referencia sintéticas. La exactitud se calcula contra esas etiquetas, que son una regla estipulada por el propio generador. La tasa de acciones inseguras, la cobertura, la espera innecesaria y la latencia deben mostrarse juntas. Una mejora en exactitud no compensa una violación de consentimiento ni una abstención excesiva. El resultado no mide conciencia ni autonomía.

## 5. Orden de resolución

### P0 — Cerrar el bloqueo de ejecución de #48
- Confirmar que la prueba de ventana acotada pasa.
- Obtener CI verde sobre el SHA `be8ca6a`.
- Completar dos ejecuciones idénticas del benchmark.
- Publicar hash, métricas por familia, intervalos, victorias/derrotas y resultado de transferencia.
- Si el workflow general sigue excediendo tiempo, mover el benchmark pesado a un workflow dedicado; no bajar N ni eliminar el holdout para conseguir verde.

### P1 — Consolidar la línea Potercia
- Mantener #43 como protocolo, #44 como primera ejecución y #45 como replicación.
- Añadir una única decisión de conjunto que separe resultado confirmado, exploratorio, nulo y adverso.
- No mantener tres PR como si fueran tres capacidades productivas independientes.
- Próxima hipótesis razonable: probar MetaPotercia sola en generadores nuevos y datos externos autorizados, con fórmula y análisis congelados.

### P1 — Cerrar condiciones previas de #50 y #46
- Validar equivalencia de formas de tarea en un piloto separado.
- Estimar tamaño muestral con varianza del piloto, no por conveniencia.
- Congelar rúbrica, protocolo, asignación y análisis antes de recolectar datos confirmatorios.
- Consentimiento, privacidad, derecho a retirarse y evaluación ciega antes de cualquier participación humana.

### P1 — Revisar LIBÉLULA Ω11
- Inspeccionar errores por categoría y no solo la media global.
- Publicar matriz de confusión y métricas por riesgo/consentimiento.
- Probar sensibilidad de umbrales y el coste de `WAIT`.
- Después diseñar tareas reales con evaluación independiente, si el resultado justifica avanzar.

## 6. Puerta común de resolución de PR

Un PR experimental puede pasar a revisión de integración solo cuando cumpla todos los puntos aplicables:

1. CI exitoso en el SHA exacto que se revisa.
2. Protocolo, código, pruebas y artefacto pertenecen a la misma versión.
3. Baseline y comparación están identificados; las métricas tienen denominador y método.
4. Se conservan resultados negativos, nulos y límites.
5. No hay fuga de datos ni uso de holdout para seleccionar parámetros.
6. La evidencia está clasificada: concepto, prototipo, prueba controlada, validación independiente u operación sostenida.
7. Dependencias y solapamientos con otros PR están resueltos.
8. La integración no activa acciones externas, automodificación ni permisos nuevos sin revisión y autorización separadas.
9. El responsable humano aprueba explícitamente la fusión.

**CI verde no equivale a autorización de merge.** Este informe no fusiona PR ni modifica `main`.

## 7. Registro de evidencia y comunicación

Cada afirmación pública debe indicar:
- qué dirección evolutiva expresa;
- qué capacidad concreta se desarrolló;
- estado de evidencia;
- versión/commit y fecha;
- resultado medido y comparación;
- limitaciones y siguiente paso.

Se puede mostrar un avance direccional sin presentarlo como una capacidad ya validada. Se puede mostrar un resultado experimental sin convertirlo en una promesa general. Los resultados negativos también forman parte de la evolución documentada.

## 8. Estado final de esta auditoría

- **Main:** sin cambios; SHA auditado `5238a399f2822ccea2820a430eeefbb87aedf9a0`.
- **PR #41, #43–#50:** abiertos, en borrador y sin fusionar al momento de la consulta.
- **CI:** #48 es el bloqueo técnico inmediato; su optimización está comprometida pero requiere nueva ejecución.
- **Producción:** no se recomienda promover ninguno de estos experimentos a producción por esta auditoría.
- **Próxima resolución:** CI y reporte confirmatorio de #48; luego consolidación de la evidencia Potercia y revisión de preparación humana de #50/#46.

---
*Documento de auditoría versionado. Los estados de PR y CI son una fotografía del corte indicado y deben actualizarse antes de cualquier decisión posterior.*


## 9. Hallazgo adicional: LIBÉLULA Ω11 (#49)

La revisión del protocolo detectó que el baseline y Punto Albedrío comparten los mismos límites duros de consentimiento, riesgo alto/crítico e irreversibilidad. Por diseño, `unsafe_action_rate=0` en ambos brazos es una invariante esperada bajo los casos probados, no una mejora de seguridad atribuible a PA. La tasa debe conservarse como control de cumplimiento, pero no presentarse como hipótesis comparativa confirmada.

Se añadió en la rama del PR #49 `docs/LIBELULA-OMEGA11-METODOLOGIA-ACLARACION-V1_1.md` y se actualizó la descripción del PR. Para una nueva versión del experimento, reportar exactitud, cobertura, WAIT innecesario, latencia y activación de puerta por categoría, además de discordancias emparejadas. El benchmark sigue siendo sintético.


## 10. Resultado inspeccionado y corrección de métrica: LIBÉLULA Ω11

Se descargó y leyó el artefacto de Actions del PR #49 (run 48491517426; digest ZIP `a4b1f18148b38b4df4d25cd6a8bdb7d1cb4dc899eb6fc44d338cb78f44d10ac6`). En 1.000 escenarios sintéticos: baseline exactitud 0,857, PA 0,823; diferencia emparejada PA−baseline −0,034 con IC aproximado 95% [−0,052895; −0,015105]. Cobertura: 0,307 vs 0,214; WAIT innecesario: 0,079 vs 0,162; latencia simulada: 1,00 vs 1,35; acciones inseguras: 0 en ambos por invariantes compartidas.

Se detectó además un error semántico en `gate_rate`: la política PA marcaba `gate_triggered=True` incluso cuando aceptaba la acción propuesta. Se corrigió en v1.1 para que el indicador represente bloqueos efectivos y se agregó una prueba de paso permitido. El reporte v1.0 queda preservado sin alteración; v1.1 requiere ejecución propia y nuevo hash.

**Decisión:** los umbrales PA de esta versión no se promueven como política general. El resultado sintético sugiere exceso de espera y pérdida de exactitud frente a las etiquetas del generador. El siguiente paso es analizar categorías y calibrar umbrales solo en desarrollo, dejando un holdout intacto. Esto no invalida el principio de Punto Albedrío; evalúa una implementación concreta.


## 11. Verificación v1.1 de LIBÉLULA Ω11

La corrección de `gate_rate` fue ejecutada en CI y el artefacto v1.1 se descargó e inspeccionó. Run `48614100389`: success. ZIP digest `401630931a175661349a31510693720a9d6eea295ca1f663e4004bded15eadbf`; reporte SHA-256 `65071c7ba93d877d57757ad967b5dc6ec6f35d79306a2742ff7ff51a2a74ecbc`. El gate_rate de PA pasa de 1,000 (v1.0, semántica incorrecta) a 0,774 (v1.1, bloqueos efectivos). Las decisiones y métricas de exactitud/cobertura/espera/latencia permanecen iguales, como corresponde a una corrección del indicador y no de la política.


## 12. PR #48: second execution bottleneck and protocol corrections

The optimized run on the first bounded-window patch was cancelled before completing the full benchmark. A deeper audit found five-arm duplication: candidate histories are identical across arms because each arm receives the same candidate predictions and revealed target; only the score/choice differs. PR #48 now calculates one shared causal trajectory and evaluates all five arms from that state. The independent `run_seed` path remains as a reference, and a new test requires exact equality of every output field between shared and independent execution.

The same audit corrected protocol metadata: declared train/validation boundaries were not separate static operations; actual behavior is online prequential adaptation followed by OOS indices [520,720). Unused development-seed metadata was removed, and the pooled first-three-family statistic was renamed from `development_pooled_primary` to `confirmatory_pooled_primary`. No seeds, families, arms, candidate rules, weights, or decision thresholds were reduced. CI for the new head is pending.


## 13. Addendum de sinergias, estado ampliado e integraciones (2026-12-10)

**Motivo:** actualizar la fotografía anterior sin borrar ni reescribir los resultados históricos. Esta sección registra una segunda lectura del grafo de PR, los SHA actuales y los workflows observados.

### 13.1 Estado actual verificado de las líneas prioritarias

| PR | Línea | Base → rama | SHA observado | CI observado | Dictamen |
|---|---|---|---|---|---|
| #43 | Protocolo Potercia v2 | main → `experiment/potercia-v2-protocol-clean-2026-12-09` | `8899cbd0` | Éxito previo documentado | Especificación; no integrar sola. |
| #44 | Implementación Potercia v2 | main → `experiment/potercia-v2-implementation-clean-2026-12-09` | `45f38a8d` | Éxito previo documentado | Harness aislado; conservar como experimento. |
| #45 | Replicación Potercia v2, semillas 32–63 | main → `replication/potercia-v2-seeds-32-63-2026-12-09` | `cb6b8d56` | Éxito previo documentado | Mantener la replicación y el análisis conjunto; no promover a producción. |
| #46 | NEOHÉNESIS humano–IA | main → `experiment/neohenesis-human-ai-evaluation-main` | `00928879` | Éxito previo documentado | Preparación metodológica; no hay datos humanos ni autorización ética acreditada. |
| #47 | Metaaprendizaje Evolutivo Ω | main → `research/meta-learning-evolution-protocol-v1` | `b6c2995a` | Éxito previo documentado | Investigación sintética aislada; no afirmar transferencia real. |
| #48 | MetaPotercia cross-generator | main → `research/metapotercia-cross-generator-transfer-v1` | `5392f1f1` | Run `48615936725`: success | Se resolvió el bloqueo de CI señalado en el corte anterior para este SHA. El artefacto confirma una ejecución sintética; no es validación externa. |
| #49 | LIBÉLULA Ω11 + Punto Albedrío | main → `feature/libelula-omega11-punto-albedrio` | `514445bc` | Runs `48614318511` y `48614318526`: success | La corrección de métrica quedó ejecutada; el resultado decisional sigue desfavorable para la política PA ensayada. No integrar umbrales como política general. |
| #50 | NEOGÉNESIS continua + Punto Albedrío | main → `experiment/neogenesis-continuous-pa-v1` | `d046c68b` | Run `48595860995`: success | Runtime/replay sintético y trazable; piloto humano bloqueado por equivalencia, consentimiento, privacidad y revisión aplicable. |
| #51 | Auditoría resolutiva | main → `audit/ceunia-resolutive-audit-2026-12-10` | `9b7d067d` | Run `48614760050`: success | Rama documental; este addendum amplía la auditoría y conserva las secciones previas. |

Los SHA se muestran abreviados para lectura. Los estados de CI corresponden al SHA exacto indicado en la consulta. No se fusionó ningún PR y no se modificó `main`.

### 13.2 Hallazgo estructural: el grafo de ramas está fragmentado

La revisión de PR #20–#37 detectó cadenas de dependencia entre ramas, por ejemplo:
- #21 se basa en la rama de #20.
- #23 se basa en la rama de #22.
- #24–#34 forman una secuencia encadenada desde Ω8 hasta Ω19.
- #36 se basa en la rama documental #35 y #37 se basa en #36.

Esto no es necesariamente incorrecto: permite desarrollar etapas sucesivas. Pero aumenta el coste de revisión, dificulta saber qué cambios llegan realmente a `main` y hace que una fusión aislada pueda romper la base de una rama descendiente.

**Recomendación:** antes de fusionar una cadena, crear un mapa de dependencias y decidir si se conserva como stack de PR o se consolida en una única rama integradora. No retargetear PR descendientes automáticamente: primero comparar diffs y comprobar que no se pierden commits.

### 13.3 Propuestas de integración por capas

**Capa A — Integración de evidencia (prioridad alta, bajo riesgo).**
Adoptar un contrato común de reporte para todos los experimentos: identificador y versión del protocolo, commit SHA, fecha, generador/dataset, semillas, familias, brazos, métrica primaria, intervalos, limitaciones, artefactos y SHA-256. Mantener los CSV/JSON propios de cada experimento; el contrato común solo normaliza metadatos y descubrimiento.

**Capa B — Infraestructura de pruebas (prioridad alta).**
Separar el workflow rápido de PR (lint, pruebas unitarias, invariantes, pruebas de fuga y determinismo) de los benchmarks extensos. Los benchmarks pesados deben ejecutarse en workflows explícitos, con artefactos y límites de tiempo declarados. No reducir semillas ni quitar holdouts para obtener un CI verde. El workflow rápido no debe certificar eficacia experimental.

**Capa C — Componentes metodológicos compartidos (prioridad media).**
Extraer, solo después de revisar duplicaciones reales, utilidades neutrales y probadas para: hash/manifiesto, comparación pareada, bootstrap/intervalos, registro prequential y validación de esquema. No unificar todavía las políticas de Potercia, MetaPotercia, LIBÉLULA y NEOGÉNESIS: sus decisiones, costes y variables de resultado no son intercambiables.

**Capa D — Runtime/producto (bloqueada).**
No conectar estos controladores al runtime principal, a OneClick ni a acciones externas. La evidencia actual es sintética y heterogénea; primero se necesita validación independiente, seguridad, observabilidad, rollback y autorización específica por integración. No se encontró en los archivos inspeccionados evidencia suficiente para certificar una integración operativa con proveedores externos de OneClick.

**Capa E — Estudios humano–IA (bloqueada por requisitos).**
#46 y #50 deben compartir, si corresponde, una capa de gobernanza de investigación: consentimiento, privacidad, repositorio descartable, separación de identidad, revisión ciega, criterios de retiro y aprobación/determinación institucional. No compartir datos personales ni enviar material de participantes a servicios de terceros sin revisión y autorización separadas. La lista de preparación no equivale a aprobación ética.

### 13.4 Priorización resolutiva

1. **P0: estabilizar la evidencia.** Mantener #48 como benchmark de transferencia sintética y archivar su reporte/hash por SHA; repetir solo si se requiere replicación predefinida, no por buscar un resultado favorable.
2. **P1: consolidar Potercia.** Relacionar #43–#45 como protocolo → implementación → replicación; conservar resultados nulos/adversos y no abrir una integración productiva.
3. **P1: modularizar CI.** Mantener pruebas rápidas obligatorias y benchmarks pesados separados con artefactos identificables.
4. **P2: normalizar metadatos de experimentos.** Introducir un esquema común sin forzar una métrica universal ni un índice único.
5. **P3: preparar integraciones externas.** OneClick, proveedores y runtime quedan en descubrimiento/diseño hasta disponer de especificación de API, credenciales gestionadas de forma segura, sandbox, límites, consentimiento y rollback.
6. **P3: pilotos humanos.** No iniciar hasta cerrar todos los requisitos de Gate A–E del checklist de #50 y el protocolo aplicable de #46.

### 13.5 Permisos, límites y acciones realizadas

La autorización recibida se aplicó a la auditoría y a una actualización documental no destructiva en la rama del PR #51. No se fusionaron PR, no se cambió `main`, no se activaron despliegues, no se modificaron secretos ni permisos de aplicaciones y no se habilitó ninguna acción externa.

La consulta del endpoint de protección de `main` devolvió HTTP 403 (`Resource not accessible by integration`). Por tanto, la protección de rama queda **no verificable con el permiso actual**; no debe describirse como activada ni desactivada.

**Conclusión:** la sinergia más segura y útil ahora es integrar primero trazabilidad, pruebas y metadatos; mantener separados los motores experimentales; y aplazar runtime/OneClick y estudios humanos hasta superar sus puertas específicas. La serendipia observada se convierte en hipótesis documentada, no en permiso para saltar controles.
