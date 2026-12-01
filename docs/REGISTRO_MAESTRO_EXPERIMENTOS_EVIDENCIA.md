# CEUNIA Ω — Registro maestro de experimentos y evidencia

**Versión:** 1.0  
**Estado:** índice de incorporación. No es un resultado experimental ni certifica los experimentos enumerados.

## Registro inicial

| ID | Dominio | Clase epistemológica | Estado | Próxima acción |
|---|---|---|---|---|
| NASA-POWER-2026-10 | Predicción ambiental | Resultado reportado | Pendiente de reproducción independiente | Recuperar dataset, código, particiones, logs y hashes |
| CEUNIA-FINANCE-HISTORICAL | Finanzas | Resultados históricos mencionados | No incorporado: faltan artefactos en este PR | Importar archivos originales y recalcular baseline/benchmark |
| FIBONACCI-TESLA-INFORMATIONAL-TIME | Matemática / hipótesis temporal | Hipótesis de investigación | No validada en este registro | Especificar definiciones, secuencias, nulos y pruebas fuera de muestra |
| PENDULUM-EQUINOX-SPACETIME | Física / hipótesis | Hipótesis de investigación | No validada en este registro | Definir variables observables, predicciones falsables y controles |
| CEUNIA-COEVOLUTION | Sistemas sociotécnicos | Programa experimental | Pendiente de protocolos y datasets | Separar métricas, grupos de control y evaluación independiente |

## Campos obligatorios por experimento

- `experiment_id`, versión, dominio, autoría/procedencia y fecha.
- Pregunta, hipótesis, predicción cuantitativa y criterio de falsación.
- Dataset, licencia, período, unidad de análisis y SHA-256 de cada artefacto.
- Código/commit, entorno, dependencias, semillas y parámetros.
- Baseline, particiones, tamaño de muestra y métricas con incertidumbre.
- Placebo/control negativo, pruebas de sensibilidad y análisis de leakage, cuando sean pertinentes.
- Resultados positivos, nulos, negativos, exclusiones y desviaciones del protocolo.
- Reproducción, revisor independiente, decisión de Punto Albedrío y limitaciones.

## Regla de integridad

Los documentos originales se preservan sin modificación. Las normalizaciones y reinterpretaciones se guardan como registros derivados, enlazados a los originales. Ninguna hipótesis se transforma en hecho por repetición, semejanza numérica o coincidencia retrospectiva.
