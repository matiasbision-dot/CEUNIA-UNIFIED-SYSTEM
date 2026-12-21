# CEUNIA Ω1: Potencia, Potercia y Serendipia, integración evolutiva

**Estado:** contrato técnico implementado en rama de integración; CI/merge pendientes.  
**Propósito:** recuperar los antecedentes sin perder procedencia y asignar cada capacidad a su capa correcta.

## Taxonomía

| Concepto | Definición | Ubicación |
|---|---|---|
| Potencia | Capacidad disponible para producir resultados útiles dentro de un presupuesto | Observabilidad de recursos/capacidad |
| Metapotencia | Evaluación y regulación de distribución de potencia fija y dinámica | Política de asignación, con registro de hipótesis |
| Potercia | Adaptación o conservación de trayectoria ante desviaciones, considerando desempeño, inercia, tiempo y costo | Experimentos adaptativos y Learning Continuum |
| Metapotercia | Evaluación de fiabilidad/contexto de Potercia y ajuste de criterios | Capa meta-adaptativa y ablaciones |
| Serendipia | Hallazgo inesperado que termina siendo relevante y verificable | Descubrimiento y Memoria Viva |
| Metaserendipia | Observación y mejora del proceso de exploración, detección, validación y aprovechamiento | Evaluación del proceso de descubrimiento |
| Serendipia institucional | Hallazgo verificado adoptado por una organización con evidencia de uso/decisión | Aprendizaje organizacional e INTER-IA |

**Nomenclatura:** el 20-12-2026 el usuario corrigió las variables experimentales a **Potercia** y **Metapotercia**. Potencia/Metapotencia permanecen como conceptos de capacidad y asignación, no como alias de los índices experimentales.

## Genealogía recuperada de conversaciones

- **09-10-2026:** el usuario describió Potencia, Metapotencia, Serendipia, Serendipia institucional y Metaserendipia como métricas CEUNIA; mencionó una variable dinámica derivada de una fija y pistas literales “Cart” y “Elitherlytail Big Bang Transformation”, pendientes de identificación.
- **18-10-2026:** CEUNIA-E PACR v0.1/v0.2/v0.3; aprendizaje tras cada resultado, Potercia/Metapotercia, deriva, PA y trazabilidad hash.
- **10-11-2026:** incorporación de las cuatro familias, grados evolutivos y capas semánticas; escala 0–5 y métricas exploratorias de frecuencia, relevancia, conexiones, oportunidades, resultados y reproducibilidad.
- **16-11-2026:** autonomía RV→RM→RF; Potercia como dinámica potencia-inercia; Metapotercia como transformación/regulación; Metaserendipia como descubrimiento de oportunidades inesperadas; Serendipia institucional como conversión a valor colectivo. Se preserva el resultado negativo donde el selector meta no superó al comparador fijo en dos regímenes.
- **20-12-2026:** corrección terminológica Potercia/Metapotercia; familias candidatas P-UTIL/P-CAL/P-ROB, I-FUNC/I-FRIC, MP-REG/MP-RES/MP-PA, S-DET/S-VAL/S-UTIL y MS-OBS/MS-LEARN/MS-COST. Ninguna es métrica definitiva validada.

No se inventan IDs ni citas literales de chats. Los resúmenes de conversaciones no sustituyen exportaciones originales para trazabilidad exhaustiva.

## Inventario de código, Colab y experimentos

- `Untitled125.ipynb`: CEUNIA Core v1.1, prototipo temprano con estados Potercia/MetaPotercia.
- `Untitled130.ipynb`: CEUNIA TOTAL v1.3; protocolo v2 detectó señales calculadas pero no conectadas al selector, Potercia agrupada entre candidatos y brazos duplicados.
- `experiments/ceunia_e_metacode_v01.py` a `v03.py` y reportes: PACR sintético, aprendizaje online, deriva y cadena hash.
- `experiments/POTERCIA_V2_PROTOCOL.md`, `potercia_v2.py`, replicación seeds 32–63 y protocolo cross-generator: investigación v2 aún separada de producción.
- `metapotercia_omega_v1.py` en la Biblioteca: benchmark sintético, cuatro familias, cinco brazos y pesos provisionales.
- `CEUNIA_TRUE_MODE_OMEGA3_ONE_CELL.py`, `OMEGA4_ONE_CELL.py` y CER: activos de TRUE MODE; atribución específica a serendipia requiere inspección individual.
- PR #275: MVP META-SERENDIPIA Ω v0.1, tres rondas, asociaciones voluntarias, sorpresa/confianza, metaobservación, PA y exportación JSON local.
- PR #250: VES v1.0, evaluador, esquemas CER y kit de integración. Rama divergida; se portan contratos selectivamente, no se fusiona en bloque.

## Resultados históricos y límites

| Experimento | Resultado recuperado | Estado |
|---|---|---|
| Poterciador v1.0 | MSE 0.376434 → 0.174477; mejora reportada 53.033%; 32/32; QPI 215.749 | Histórico, pendiente de reproducción del notebook, seeds, splits y QPI |
| PACR v0.1 | 7.200 observaciones; log-loss 0.467776 vs 0.693147 baseline fijo 0.5 | Sintético; comparador débil |
| PACR v0.2 | Potercia media ~0.3632; Metapotercia ~0.0080; 7.197 actualizaciones | Sintético; baseline secuencial débil |
| PACR v0.3 | 60.000 observaciones, 20 semillas; drift-aware log-loss 0.395566 vs 0.453658 modelo online simple; post-switch 100 = 1.276993 | Sintético; faltan ablaciones/IC y comparadores competitivos |
| Untitled130 v1.3 | baseline MAE 0.07820418; Core 0.07796756; CEUNIA_TOTAL 0.07840658 | Sin superioridad robusta; corrección causal propuesta en PR #41 |
| Potercia v2 | señales diferenciadas conectadas al selector | PR #43/#44; revisar outputs/CI antes de promoción |
| Replicación Potercia v2 | seeds 32–63, disjuntos de 0–31 | PR #45 abierto |
| MetaPotercia cross-generator | cuatro generadores y holdout estructural | PR #48 abierto; sintético, no evidencia externa |
| MetaPotercia histórica | ΔMAE −0.00027677 (−0.3541%); 41/64 wins; IC corregido [−0.00050263, −0.00005092] | Señal sintética pequeña; Potercia sola no mejoró y PM combinado tuvo IC marginal que incluía cero |
| Meta-serendipia MVP | explorador local de tres rondas | PR #275; revisión funcional de navegador pendiente |

No combinar cifras entre familias ni construir score global sin unidad, denominador, baseline, población, incertidumbre y validación específica.

## Contrato técnico incorporado

`ceunia/evolutionary_capabilities.py` conecta estas capacidades con NEOGÉNESIS:
- `PowerSnapshot`: capacidad fija/dinámica, asignación, reservas y utilización, sin score opaco.
- `PowerAllocationChange`: hipótesis de reasignación; no autoriza ni ejecuta.
- `DiscoveryRecord`: sorpresa, novedad, relevancia, estado, método de verificación y evidencia.
- Serendipia verificada exige hallazgo inesperado, método y evidencia.
- Serendipia institucional exige además adopción y evidencia organizacional.
- `MetaSerendipityMetrics`: precisión de validación, rendimiento de descubrimiento, tasa de falsos descubrimientos y costo por hallazgo verificado.
- Potercia/Metapotercia conservan sus experimentos versionados y adaptadores existentes; no se duplica su motor.

## Ubicación arquitectónica

```text
ceunia/evolutionary_capabilities.py  # capacidad y ciclo de descubrimiento
ceunia/evidence_adapters.py          # validación de reportes experimentales
ceunia/learning_continuum.py         # comparación y admisión de evidencia
ceunia/neogenesis_runtime.py        # ledger CER, evaluación y PA
experiments/potercia_v2.py           # benchmark causal Potercia
experiments/ceunia_e_metacode_v0*.py # PACR
experiments/meta-serendipia-omega/   # instrumento exploratorio
tests/test_evolutionary_capabilities.py
```

## Gobernanza

1. Los hallazgos comienzan como candidatos, no como hechos.
2. Novedad, sorpresa y confianza autoinformada no equivalen a verdad.
3. Refutaciones, falsos positivos, resultados nulos y costos se conservan.
4. La adopción institucional requiere evidencia de uso/decisión.
5. Sin pesos globales ni score universal en esta iteración.
6. PA recomienda revisar o conservar una ruta; no autoriza ni ejecuta.
7. Hashes prueban integridad de bytes, no autenticidad ni veracidad.


## 8. Recuperación adicional desde la Biblioteca CEUNIA

Se recuperaron y conservaron los artefactos originales que no estaban en el repositorio:

- `experiments/CEUNIA_POTERCIADOR_INTEGRADO_v2.py`, su reporte JSON y CSV.
- `experiments/CEUNIA_MetaPotercia_Omega_v1.ipynb` y `experiments/metapotercia_omega_v1.py`.

### Poterciador Integrado v2 (18-10-2026)

Ejecución sintética reportada: 6.000 observaciones por semilla, tres semillas, ocho variantes; además, tarea sintética retenida con tres semillas nuevas. Protocolo prequential: predecir, puntuar tras revelar la etiqueta y actualizar después.

| Variante | Log-loss medio, tarea principal | Log-loss medio, tarea retenida |
|---|---:|---:|
| Base | 0.547771 | 0.573716 |
| Adaptativo | 0.532064 | 0.564675 |
| Poterciador | 0.532064 | No evaluado en esta variante retenida |
| Integrado | 0.533159 | 0.565947 |

**Hallazgo metodológico:** Poterciador y Adaptativo producen exactamente el mismo resultado en el reporte principal; por lo tanto, esta ejecución no aísla una contribución adicional de Potercia frente al brazo adaptativo. El brazo Integrado tampoco supera al Adaptativo en esta corrida. No se calcularon pruebas inferenciales en el reporte. Mantener como experimento exploratorio sintético.

### MetaPotercia Ω v1.0

El notebook Colab ejecuta el script local con `numpy`, `pandas` y `matplotlib`. El benchmark define cuatro familias sintéticas, cinco brazos, 20 semillas por familia en el piloto y 100 para una futura corrida confirmatoria. Sus pesos D/T/R/A/E son provisionales; el índice compuesto no es un estándar validado. La integración conserva el script y su runner, pero no declara ejecutada una nueva corrida de confirmación.

### Procedencia y límites

Estos activos fueron recuperados de la Biblioteca CEUNIA y copiados sin modificar su contenido original. Los reportes son evidencia histórica del entorno descrito en cada archivo; no se presentan como replicación independiente. El código de MetaPotercia v1.0 conserva sus propios pesos y reglas, separado del benchmark Potercia v2 y de PACR v0.1–v0.4.
