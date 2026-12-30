# CEUNIA Metric Evaluator v1
**Estado:** implementación de referencia experimental · no certifica conformidad ni valida por sí sola los constructos.

## Objetivo
Calcular observaciones métricas trazables sin convertir ausencia de datos en cero y sin agregar constructos de unidades diferentes en una puntuación arbitraria.

## Uso
```bash
python scripts/ceunia_metric_evaluator.py examples/ceunia_metric_observations_v1.json
python scripts/ceunia_metric_evaluator.py examples/ceunia_metric_observations_v1.json -o report.json
python -m unittest discover -s tests -p "test_ceunia_metric_*.py" -v
```

## Contrato de entrada
La entrada es un arreglo JSON de observaciones. El contrato normativo de datos está en `schemas/ceunia-metric-observation-v1.schema.json`. Cada observación debe identificar métrica, familia, numerador/denominador o valor explícito, unidad, ventana, tarea, baseline, versión metodológica, fecha y referencias de evidencia.

## Reglas
- Las métricas de razón se calculan como numerador / denominador solo si ambos existen y el denominador es mayor que cero.
- Denominador cero o datos faltantes producen UNKNOWN, nunca cero.
- Denominador negativo produce INVALID.
- MS-COST requiere valor explícito y unidad.
- Los promedios descriptivos solo se muestran dentro de cada métrica. No deben compararse entre tareas, ventanas, unidades o métodos incompatibles.
- No se calcula índice compuesto: faltan escalas comunes, pesos preregistrados y validación del constructo.
- El evaluador calcula medidas suministradas; no prueba que los eventos sean verdaderos ni que los datos de entrada sean completos. Las referencias CER deben auditarse por separado.

## Límites actuales
La versión inicial no infiere oportunidades a partir de texto libre, no clasifica automáticamente serendipia, no estima causalidad y no emite recomendaciones automáticas de acción. Primero se requiere instrumentación CER y validación externa de cada definición operacional. El evaluador es una base ejecutable para pruebas, no un estándar certificado.
