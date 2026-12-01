# CEUNIA Ω — Registro maestro de experimentos y evidencia

**Versión:** 1.1. **Estado:** índice de incorporación; no certifica los experimentos enumerados.

| ID | Dominio | Clase epistemológica | Estado | Próxima acción |
|---|---|---|---|---|
| NASA-POWER-2026-10 | Predicción ambiental | Resultado reportado | Pendiente de reproducción independiente | Recuperar dataset, código, particiones, logs y hashes |
| CEUNIA-E-PACR-0.1–0.3 | Aprendizaje online | Benchmark sintético | Reproducibilidad del código original pendiente de auditoría; sin validez externa | Ejecutar versiones originales y comparar con v0.4 |
| CEUNIA-E-PACR-0.4 | Aprendizaje y deriva | Benchmark sintético con ablaciones | CI y ejecución reproducible requeridas | Ejecutar 20 semillas y preservar reporte completo |
| CEUNIA-COMMERCIAL-0.4.1 | Priorización comercial | Rubric de supuestos | Sensibilidad reproducible; no evidencia de mercado | Entrevistas y pilotos pagos; registrar también no-compras |
| CEUNIA-FINANCE-HISTORICAL | Finanzas | Resultados históricos mencionados | No incorporado: faltan artefactos | Importar originales y recalcular baseline/benchmark |
| FIBONACCI-TESLA-INFORMATIONAL-TIME | Matemática / hipótesis temporal | Hipótesis | No validada en este registro | Definir secuencias, nulos y pruebas fuera de muestra |
| PENDULUM-EQUINOX-SPACETIME | Física / hipótesis | Hipótesis | No validada en este registro | Definir variables observables, predicciones falsables y controles |
| CEUNIA-COEVOLUTION | Sistemas sociotécnicos | Programa experimental | Pendiente de protocolos y datasets | Separar métricas, controles y evaluación independiente |

## Campos obligatorios
Identificador, versión, dominio, autoría/procedencia, pregunta, hipótesis falsable, predicción cuantitativa, criterio de falsación, dataset/licencia/período, SHA-256 de artefactos, código/commit, entorno, dependencias, semillas, baseline, particiones, tamaño muestral, métricas e incertidumbre, controles negativos/placebos, leakage cuando corresponda, resultados positivos/nulos/negativos, exclusiones, desviaciones, reproducción, revisor independiente, decisión de Punto Albedrío y limitaciones.

## Integridad
Los documentos originales se preservan sin modificación. Normalizaciones e interpretaciones se guardan como registros derivados enlazados a los originales. Ninguna hipótesis se transforma en hecho por repetición, semejanza numérica o coincidencia retrospectiva.
