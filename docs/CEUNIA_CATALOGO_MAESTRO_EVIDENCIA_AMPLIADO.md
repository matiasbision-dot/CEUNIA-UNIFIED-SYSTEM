# CEUNIA Ω — Catálogo maestro ampliado de evidencia experimental

**Estado del documento:** catálogo histórico ampliado y contrato de recuperación; no implica validación científica externa ni reproducción automática de todas las métricas. Los resultados requieren sus artefactos y protocolos originales.  
**Criterio rector:** evidencia antes que entusiasmo. Distinguir ejecución, simulación, resultado reportado, diseño y línea pendiente. Conservar resultados nulos y negativos.

## 1. Reglas de clasificación

- **Ejecución sintética reproducible:** existe código/protocolo y ejecución local o CI sobre datos sintéticos; acredita comportamiento dentro de ese entorno, no eficacia externa.
- **Resultado histórico reportado:** hay métricas recuperadas de antecedentes, pero el artefacto/protocolo original requiere auditoría.
- **Diseño/documentación:** existe propuesta, arquitectura o registro, pero no experimento ejecutado que mida eficacia.
- **Pendiente de recuperación:** no se recuperó evidencia suficiente para reconstruir protocolo y resultado.
- **No inferir:** hashes prueban integridad de bytes comparados, no verdad; throughput de agentes lógicos no equivale a agentes autónomos; conducta conversacional no demuestra conciencia subjetiva.

## 2. Seis hitos cuantitativos históricos

Las cifras de esta sección proceden de antecedentes internos recuperados. No son una comparación homogénea: los experimentos usan métricas, baselines, generadores y protocolos distintos.

| Prioridad histórica | Experimento | Resultado registrado | Lectura y límite |
|---:|---|---:|---|
| 1 | POTERCIADOR v1.0 | MSE 0.376434 → 0.174477; mejora reportada 53.033%; 32/32 ejecuciones favorables; QPI 215.749 | Hito de adaptación. Recuperar notebook, semillas, particiones y definición exacta de QPI antes de declarar replicación independiente. |
| 2 | PA-WATCH Ω6 | mejora global reportada 23.58%; MAE citado 0.3000 → 0.2293; efecto aislado atribuido a PA −5.57%, p=0.001996 | Resultado mixto. No atribuir la mejora global a PA: el efecto específico registrado fue desfavorable. |
| 3 | CEUNICIO-64 | +10.8275%; p=0.00005 | Señal histórica favorable. Recuperar protocolo, unidad experimental, baseline y definición de los 64 clústeres. |
| 4 | Ω-CROSS-UTAT FULL | +5.788% | Resultado OOS reportado; falta recuperar intervalo, semillas y protocolo completo. |
| 5 | Ω-COEVOLVE v2.4.2 | +3.0639%; p=0.04132 | Señal favorable reportada; requiere replicación y revisión de multiplicidad/particiones. |
| 6 | META-POTERCIA | ΔMAE −0.00027677 (−0.3541%); 41/64 wins; IC corregido [−0.00050263, −0.00005092] | Señal estadística favorable en generador sintético; efecto pequeño y sin transferencia real demostrada. Potercia sola no mejoró; combinación Potercia+MetaPotercia tuvo IC que incluyó cero marginalmente. |

**Advertencia de ranking:** el orden es histórico/arquitectónico, no una tabla de eficacia comparable. META-POTERCIA tiene una de las señales estadísticas mejor respaldadas de este conjunto, aunque su efecto es pequeño.

## 3. Tres líneas adicionales recuperadas

### 7. CEUNIA Metaagencia 10K — ejecución de escalabilidad sintética

**Artefacto mencionado:** `CEUNIA_007_Metaagencia_10k.py`.

Antecedente de ejecución recuperado:
- 10 agencias, 100 celdas y 10.000 agentes lógicos/tareas.
- 10.000 registros CER reportados.
- 9/9 controles superados.
- Tiempo reportado: 0.102365 s; throughput calculado/reportado: 97.689,9 tareas/s.
- Datos sintéticos y proceso local único.

Variante Scale-Max v0.2 reportada:
- 0.193407 s; 51.704,34 casos/s.
- 10.000/10.000 hashes reportados.

Otra auditoría de planificación CEUNIA v1.1:
- 20 pensadores, 1.140 combinaciones, 108 asignaciones.
- 10.000 slots simulados; **0 agentes autónomos reales**.
- 2 archivos candidatos; 0 experimentos financieros reproducidos.
- CER válido en 1 registro; hash final registrado: `a728640a85f0fc651976da66c8da2bf866ccc7478542c4b0109307b9dea35abf`.

**Interpretación:** sí hay antecedentes de ejecución sintética y pruebas de integridad/throughput; no prueban 10.000 agentes autónomos concurrentes, distribución entre máquinas, independencia cognitiva ni desempeño social. Mantener separados el benchmark de agentes lógicos y el inventario de 10.000 slots simulados.

**Estado:** ejecución sintética histórica reportada; recuperar archivo, commit, log y artefacto originales para repetir desde cero.

### 8. CEUNIA TRIAD — asesoramiento mediante tríadas de pensadores

**Primera referencia recuperada:** 23-09-2026, 00:02:51 (Argentina): “CEUNIA TRIAD-01: Fibonacci × Tesla × Einstein”.  
Marco conceptual documentado poco después: **Estructura → Fenómeno → Relación → Metaobservación**.

Combinaciones y registros posteriores:
- Tríada Fibonacci–Tesla–Einstein como primera referencia.
- Comités propuestos: Tesla–Fibonacci–Einstein y Newton–Da Vinci–Platón.
- Una tríada manual recuperada: Greenberg + Hopkins + Heráclito.
- CEUNIA v1.1 registró 20 pensadores, 1.140 combinaciones y 108 asignaciones; esto describe combinatoria/asignación registrada, no 1.140 deliberaciones validadas ni 108 resultados superiores.

**Interpretación:** hito de diseño de inteligencia colectiva y asesoramiento multiperspectiva. Para convertirlo en experimento comparativo hace falta conservar prompts/versiones, roles, criterios de selección, respuestas individuales, síntesis, evaluadores ciegos y comparación contra asesor único/baseline.

**Estado:** evidencia documental de diseño y uso manual; no hay resultado cuantitativo de eficacia recuperado. No atribuir capacidades reales a los pensadores históricos: son marcos/perspectivas simuladas por modelos.

### 9. Riesgo y control de deriva — línea experimental distribuida

No se recuperó un único experimento financiero/de riesgo con un resultado agregado válido. Sí existen componentes experimentales cercanos:

- **PR #21 — Ω6 Drift Monitor Gate:** monitor de deriva y compuerta conservadora; pruebas sintéticas para historial insuficiente, deriva persistente, reset por señal negativa, señales malformadas y recuperación tras pico aislado. No actualiza modelos ni ejecuta acciones; no es calibración en entorno real.
- **PR #57 — CEUNIA TERRITORIAL Ω1:** simulador multiagente sintético de territorios, propuestas y decisiones CONTINUE / COOPERATE / WAIT / STOP; incorpora permisos, riesgo, capacidad y confianza. No usa GPS ni prueba beneficios sociales/conciencia.
- **PR #62 — CEUNIA SYNERGY Ω:** contratos experimentales MCP/A2A y trazas; pruebas de riesgo, aprobación, agentes habilitados, skills, HTTPS e integridad. No implementa transporte MCP/A2A real ni tareas remotas.

**Interpretación:** evidencia de ingeniería y controles sintéticos de riesgo, no prueba de reducción de pérdidas, calibración probabilística ni eficacia en producción.

**Estado:** prototipos y pruebas sintéticas en PRs; revisar CI/artefactos vigentes antes de promoverlos como experimentos concluyentes.

## 4. Experimento financiero — recuperación pendiente

Objetivo histórico del usuario: investigar predicción del valor de mercado de acciones y estudiar una métrica evolutiva SAEA que combine robustez predictiva, adaptabilidad y coherencia de decisiones.

Antecedentes:
- Plan de recuperación F01–F06: localizar código/datos; parámetros; baseline y validación temporal; costos/slippage/riesgo; reejecución; conservar resultados favorables, neutrales y desfavorables.
- Auditoría CEUNIA v1.1: **0 experimentos financieros reproducidos**.
- PR #7 de MetaCode Ω 2.0 deja finanzas en investigación/simulación y exige archivos originales, código/commit, entorno, particiones temporales, baseline, métricas, costos, controles, análisis de leakage, logs y hashes.
- No confundir NASA POWER con el experimento financiero: NASA POWER es una línea de datos ambientales/predictivos distinta. Sus métricas informadas no validan una estrategia bursátil.

**Estado:** línea de investigación documentada; sin backtest financiero original reproducido en la evidencia recuperada. No hay base para afirmar rentabilidad, alpha ni ventaja de mercado. Sin ejecución de operaciones.

## 5. MULTIVOZ — activación y evaluación de perspectivas

La línea MULTIVOZ fue mencionada como experimento de activación de múltiples voces/agentes asesores, pero no se recuperó todavía un artefacto con protocolo, número de voces, logs, métricas ni resultado atribuible a esa activación.

**Diseño mínimo para recuperación/reproducción:**
1. Fijar tarea, contexto y baseline de una sola voz.
2. Registrar cada voz por separado, su rol, versión y evidencia utilizada.
3. Ejecutar síntesis con trazabilidad de acuerdos, desacuerdos y fuentes.
4. Comparar calidad, factualidad, diversidad útil, calibración, costo/latencia y tasa de errores.
5. Incluir evaluación ciega y ablation: voces individuales, combinación sin moderador y combinación con moderador.
6. Mantener PA consultivo: puede recomendar pausa o revisión, no ejecutar ni conceder autonomía.

**Estado:** línea conceptual/experimental pendiente de recuperación; no publicar mejora porcentual hasta encontrar el log o repetir el ensayo.

## 6. Integración transversal: cómo se conectan sin mezclar evidencias

| Línea | Aporte a la arquitectura | Evidencia actual |
|---|---|---|
| POTERCIADOR / META-POTERCIA | adaptación y selección de intervención | resultados sintéticos históricos; MetaPotercia con replicación de 64 semillas reportada |
| PA-WATCH / Drift Gate | observación, evaluación y regulación | resultado histórico mixto + pruebas sintéticas |
| CEUNICIO-64 | organización multicapa | resultado histórico reportado |
| TRIAD / MULTIVOZ | diversidad de perspectivas y síntesis | diseño/documentación; eficacia comparativa pendiente |
| Metaagencia 10K | escalabilidad de agentes lógicos y trazabilidad | benchmark sintético local reportado; no agentes autónomos distribuidos |
| Riesgo / TERRITORIAL / SYNERGY | límites, permisos, capacidad, confianza y contratos | prototipos y pruebas sintéticas |
| Finanzas / SAEA | predicción temporal y evaluación de decisiones de mercado | investigación pendiente; 0 backtests reproducidos en auditoría v1.1 |

## 7. Protocolo de promoción de evidencia

Un resultado solo puede ascender de estado cuando se adjunten:
- fuente original y hash SHA-256 del archivo exacto;
- commit/branch y versión del entorno;
- protocolo, unidad experimental, semillas y particiones;
- baseline y métricas con unidades;
- controles, ablations, leakage y multiplicidad;
- logs completos y artefacto de salida;
- repetición independiente cuando se afirme replicación;
- limitaciones, resultados negativos y decisiones de Punto Albedrío.

Estados recomendados: `PROPOSED` → `IMPLEMENTED` → `SYNTHETIC_RUN` → `REPRODUCED` → `INDEPENDENTLY_REPLICATED` → `EXTERNALLY_VALIDATED`. No saltar estados ni derivar conciencia subjetiva de métricas de rendimiento.

## 8. Prioridades de recuperación

1. **P0 — Metaagencia 10K:** recuperar `CEUNIA_007_Metaagencia_10k.py`, logs, hashes y commit; repetir benchmark y medir límites de concurrencia real.
2. **P0 — Triadas:** recuperar `CEUNIA_TRIADAS_CER.jsonl` y archivos candidatos; auditar las 4 tríadas únicas, 1.140 combinaciones y 108 asignaciones sin asumir que todas se ejecutaron.
3. **P1 — Riesgo:** consolidar resultados de Ω6 Drift Gate, TERRITORIAL Ω1 y SYNERGY Ω en un benchmark de riesgo separado de pruebas de software.
4. **P1 — Finanzas:** localizar datasets/código originales y reconstruir F01–F06 con walk-forward, costos, slippage, drawdown, riesgo y controles de leakage. No operar.
5. **P1 — MULTIVOZ:** localizar los logs del ensayo original; si no existen, etiquetar como nuevo experimento y comparar contra baseline de una voz.
6. **P2 — Integración:** vincular estos registros al Learning Continuum sin colapsar métricas ni convertir importación documental en nueva validación.

**Conclusión:** CEUNIA dispone de hitos cuantitativos históricos, pruebas sintéticas de escalabilidad y componentes de control, además de líneas de inteligencia colectiva, finanzas y MULTIVOZ que requieren recuperación o nueva evaluación. El registro conserva ese valor sin presentar simulaciones, diseños o cifras históricas como evidencia externa validada.


## 9. Contrato de integración con Learning Continuum / NEOGÉNESIS

**Relación con PR #74:** `CEUNIA Ω: evidence-first Learning Continuum integration contract`  
URL: https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/74

PR #74 es el antecedente del contrato de importación de artefactos y continúa como propuesta Draft, no fusionada. La rama `main` ya contiene un Learning Continuum y un runtime NEOGÉNESIS locales incorporados en PR #218, además de continuidad offline y puente de evidencia UNKNOWN. Sin embargo, los importadores y adaptadores específicos de PACR v0.4, Potercia v2, Learning Ω EXP-001 y las familias de este catálogo no se deben considerar integrados por esa sola razón. Este catálogo no debe importarse como un único resultado ni convertirse en un score universal. Cada familia requiere adaptadores explícitos y pruebas de comparabilidad.

### 9.1 Familias y tratamiento de importación

| Familia canónica | Registros a vincular | Dominio | Estado inicial de importación |
|---|---|---|---|
| `HIST-POTERCIADOR-V1` | POTERCIADOR v1.0 | Predicción/adaptación | `REPORTED_HISTORICAL`; no promover a replicado sin artefacto |
| `HIST-PA-WATCH-O6` | PA-WATCH Ω6 | Decisión/observación | `MIXED`; separar efecto global de efecto específico PA |
| `HIST-CEUNICIO-64` | CEUNICIO-64 | Arquitectura multicapa | `REPORTED_HISTORICAL` |
| `HIST-CROSS-UTAT-FULL` | Ω-CROSS-UTAT FULL | Evaluación OOS | `REPORTED_HISTORICAL` |
| `HIST-COEVOLVE-242` | Ω-COEVOLVE v2.4.2 | Coevolución/adaptación | `REPORTED_HISTORICAL` |
| `SYN-METAPOTERCIA-64S` | MetaPotercia, 64 semillas | Predicción sintética | `SYNTHETIC_REPLICATED`; limitar a su generador |
| `SYN-METAAGENCY-10K` | Metaagencia 10K / Scale-Max | Escalabilidad sintética | `SYNTHETIC_REPORTED`; separar agentes lógicos de slots |
| `DES-TRIAD-01` | Fibonacci–Tesla–Einstein y otras tríadas | Asesoramiento multiperspectiva | `DESIGN_ONLY` hasta recuperar respuestas y evaluaciones |
| `SYN-RISK-DRIFT-GATE` | Ω6 Drift Monitor Gate | Riesgo/deriva | `SYNTHETIC_TESTS`; pruebas de software, no eficacia de riesgo |
| `SYN-TERRITORIAL-O1` | TERRITORIAL Ω1 | Interacción multiagente | `SYNTHETIC_SIMULATION` |
| `SYN-SYNERGY-O` | SYNERGY Ω | Contratos y trazas de agentes | `SYNTHETIC_CONTRACT_TESTS` |
| `PEND-FINANCE-SAEA` | Finanzas / SAEA / F01–F06 | Finanzas | `PENDING_SOURCE_RECOVERY`; no backtest reproducido |
| `PEND-MULTIVOZ` | Activación MULTIVOZ | Síntesis de perspectivas | `PENDING_SOURCE_RECOVERY`; sin métrica atribuible recuperada |

### 9.2 Campos mínimos por registro

Cada adaptador debe emitir, sin sobrescribir el artefacto original:

- `evidence_id`, `family_id`, `experiment_name`, `version`, `source_artifact_ref`;
- `source_commit`, `source_branch`, `source_sha256`, `run_id`, `run_timestamp`, `environment`;
- `evidence_class`, `epistemic_status`, `domain`, `task`, `cohort`, `split`, `seed`;
- `metric_name`, `metric_value`, `metric_unit`, `direction`, `baseline_ref`, `comparison_group`;
- `sample_size`, `uncertainty_method`, `interval_lower`, `interval_upper`, `p_value` cuando existan;
- `controls`, `ablations`, `leakage_checks`, `limitations`, `negative_or_null_findings`;
- `pa_checkpoint_ref` y decisión PA cuando exista; ausencia de PA debe permanecer explícita, no completarse por inferencia.

Los campos desconocidos se guardan como nulos/ausentes con motivo; no se imputan valores. Un hash sin el contenido fuente disponible es una referencia de integridad declarada, no verificación de procedencia.

### 9.3 Reglas de comparabilidad

1. Comparar solo dentro de grupos compatibles en tarea, dominio, métrica, unidad, dirección, baseline, partición y protocolo.
2. No ordenar los seis hitos como una liga estadística: sus porcentajes no comparten denominador ni métrica.
3. No sumar métricas de rendimiento, riesgo, diversidad, latencia, escalabilidad o calidad de síntesis en un único índice.
4. No comparar el throughput local de agentes lógicos con concurrencia distribuida o autonomía de agentes.
5. No comparar tríadas/MULTIVOZ contra una voz hasta recuperar corpus, versión, prompts, evaluadores y rúbrica común.
6. Finanzas exige series temporales sin leakage, walk-forward, costos, slippage, drawdown y benchmark; no usar datos ambientales como proxy bursátil.
7. Pruebas unitarias y CI validan código/contratos; no equivalen a eficacia del sistema en el dominio objetivo.

### 9.4 Integridad, idempotencia y Punto Albedrío

- Importar por `evidence_id + source_artifact_ref + source_sha256`; la reimportación exacta debe ser idempotente.
- Si el mismo identificador llega con contenido/hash diferente, rechazar la colisión y emitir evento de conflicto, sin sobrescritura.
- Conservar `source_observed_at` separado de `imported_at`; normalizar UTC sin borrar zona y valor originales.
- Validar la cadena de integridad sobre los bytes reales del JSONL/artefacto, no solo sobre un digest declarado en metadatos.
- Mantener resultados negativos, nulos y mixtos como eventos append-only.
- Punto Albedrío es consultivo: puede recomendar `CONTINUE`, `TRANSFORM`, `WAIT` o `STOP`; no ejecuta acciones, no concede permisos ni eleva autonomía.
- Los registros de diseño, simulación y resultados históricos no auditados no habilitan progresión de capacidades ni inferencias de conciencia subjetiva.

### 9.5 Pruebas de aceptación para los adaptadores nuevos

- Importación exacta repetida sin duplicar observaciones.
- Colisión de hash/contenido rechazada y trazada.
- Ausencia de artefacto original preservada como estado reportado/pendiente.
- Métricas con unidades y dirección; intervalos ausentes no inventados.
- PA ausente, mixto o negativo conservado correctamente.
- Separación de cohortes sintéticas, simuladas, humanas y externas.
- No comparabilidad bloqueada entre finanzas, predicción, riesgo, TRIAD, MULTIVOZ y throughput.
- Reproducción determinista del import y verificación de integridad de bytes.
- Revisión del artefacto de CI y manifest antes de promoción de estado.

**Estado de integración:** contrato documental recuperado. `main` dispone de un runtime local general para registros y comparaciones, pero los adaptadores ejecutables para Metaagencia, TRIAD, riesgo, finanzas y MULTIVOZ, junto con la importación real de sus artefactos, siguen pendientes de implementación/revisión. No se declara importación efectiva por el hecho de documentar el contrato.


## 19. Potencia, Potercia y descubrimiento: inventario de integración

La genealogía, activos, notebooks, experimentos, resultados históricos y estado de las PR #8, #41, #43–45, #48, #250 y #275 se consolidan en [CEUNIA_POTERCIA_SERENDIPIA_INTEGRATION_OMEGA1.md](CEUNIA_POTERCIA_SERENDIPIA_INTEGRATION_OMEGA1.md). Se preservan resultados negativos, diseños sin ejecutar y cifras sintéticas sin mezclarlos con evidencia externa.
