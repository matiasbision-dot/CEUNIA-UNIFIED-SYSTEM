# CEUNIA-E PACR v0.4 — Observatorio experimental

**Estado:** benchmark sintético reproducible y ampliación metodológica; no validación en datos reales.

## Qué cambia respecto de v0.3
- Conserva v0.1–v0.3 y sus informes originales sin alterarlos.
- El detector de deriva evalúa ventanas completas, no superpuestas, de 50 observaciones.
- Exige dos ventanas consecutivas por encima de la primera ventana de referencia en más de 0,035 de log-loss.
- Separa dos intervenciones: reinicio de pesos y refuerzo temporal de aprendizaje (1,8× durante 80 pasos), con enfriamiento de 150 pasos.
- Compara regresión logística online, ensemble adaptativo, detector completo y dos ablaciones.
- Informa intervalos de confianza del 95% aproximados sobre diferencias emparejadas entre semillas y conserva los resultados por semilla.
- El ledger registra predicción antes de revelar la etiqueta; su hash chain detecta cambios internos, no autentica la fuente.

## Ejecución
```bash
python -m unittest tests.test_ceunia_e_observatory tests.test_ceunia_commercial_rubric -v
python experiments/ceunia_e_metacode_v04.py
python commercial/ceunia_commercial_metacode_v04_1.py
```

## Alcance y límites
La reversión de concepto es deliberada y conocida por construcción. El umbral está predeclarado para este benchmark, no calibrado en un holdout real. Los intervalos cuantifican variación entre semillas sintéticas, no validez externa. Las ablaciones separan reinicio y refuerzo, pero no agotan las posibles explicaciones causales. No se demuestra ventaja predictiva real, autonomía general, conciencia, demanda comercial ni ingresos.

## Comercial
v0.4 del rubric sumaba pesos de 0,98, aunque etiquetaba el resultado como escala 1–5. v0.4.1 normaliza los pesos para que sumen 1. Esto corrige la escala reportada, no la subjetividad de las puntuaciones. Las tasas Monte Carlo siguen siendo sensibilidad a supuestos y no probabilidades de éxito comercial. Los precios son hipótesis no validadas.

## Siguiente puerta de evidencia
Antes de cualquier afirmación de desempeño en el mundo real: dataset con licencia y hash, protocolo congelado, baseline competitivo, separación cronológica, holdout intacto, control de leakage, análisis de calibración, intervalos, ablations, reproducción independiente y reporte de resultados negativos.
