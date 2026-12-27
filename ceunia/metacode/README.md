# CEUNIA MetaCode Ω 2.0

**Estado:** evaluador y bundle CER integrados en `main`, con pruebas automatizadas. Valida estructura y consistencia del registro, no la verdad de las fuentes ni la reproducción independiente.

MetaCode convierte informes experimentales en registros CER estructurados y recomendaciones acotadas de Punto Albedrío. Distingue entre resultados reportados, metadatos de reproducción completos y auditoría independiente pendiente.

## Alcance
- Cálculo reproducible de mejora relativa MAE y comparación walk-forward.
- Validación de números finitos, tamaños de muestra, hashes SHA-256 y coherencia de configuraciones.
- Rechazo de IDs duplicados en un bundle.
- Huella determinista del contenido: el timestamp queda fuera del hash.
- Conservación de resultados negativos y límites de evidencia.
- Finanzas en investigación/simulación: no ejecuta operaciones.
- No declara activos agentes o tríadas sin logs verificables.

## Pruebas
```bash
python -m unittest tests.test_metacode_evolution -v
```

## NASA POWER: datos informados, no reproducidos
Se conservan las métricas comunicadas por el operador: 2.479 filas de origen reportadas, 99/99 configuraciones, test n=493; baseline MAE=1.2911561866, modelo MAE=1.1924114949 y walk-forward MAE=1.1846364065. La mejora aritmética modelo vs. baseline es aproximadamente 7,6478%; walk-forward vs. baseline, aproximadamente 8,248%. No se han auditado independientemente dataset, pipeline, particiones ni ausencia de leakage. Por tanto, el resultado permanece **REPORTED_RESULT_NOT_INDEPENDENTLY_REPRODUCED**.

## Experimentos pendientes
Finanzas, Fibonacci–Tesla, péndulo/equinoccios y coevolución permanecen como líneas pendientes. No se completan métricas ausentes ni se reconstruyen resultados desde menciones narrativas. Se requieren artefactos originales, código/commit, entorno, protocolo, particiones, baseline, métricas, controles/placebos, análisis de leakage, logs y hashes.

## Contrato de evidencia
1. **HYPOTHESIS:** propuesta sin prueba empírica suficiente.
2. **REPORTED:** resultado informado, sin reproducción independiente.
3. **REPRODUCED_PENDING_AUDIT:** metadatos y artefactos declarados; falta auditoría.
4. **INDEPENDENTLY_VALIDATED:** reservado para revisión independiente documentada.
5. **REJECTED / NEGATIVE:** resultado adverso o hipótesis no respaldada; se conserva.

Un hash identifica el contenido hasheado, no demuestra su verdad o autenticidad. Un registro completo no equivale a reproducción. La evaluación funcional no demuestra conciencia subjetiva.

## Gobernanza
Punto Albedrío puede recomendar continuar, mantener, reducir o detener. No concede autonomía por sí mismo. El avance requiere evidencia pertinente, pruebas de parada/reversión y aprobación humana explícita.
