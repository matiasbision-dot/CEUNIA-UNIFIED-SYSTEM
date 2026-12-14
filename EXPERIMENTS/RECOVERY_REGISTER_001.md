# CEUNIA Ω | Registro de recuperación experimental
**Registro:** EXP-RECOVERY-001  
**Fecha de recuperación:** 2026-12-14  
**Issue:** #98  
**Criterio:** conservar resultados favorables como candidatos hasta vincularlos a fuente, datos, protocolo y reproducción.

## 1. Reproducción técnica recuperada

### CEUNIA Ω v8 — aprendizaje recursivo sobre flujo sintético no estacionario

**Estado:** `REPRODUCED_LOCALLY`  
**Alcance:** reproducción del mismo script y protocolo en un runtime separado; no equivale a validación externa.

| Parámetro | Resultado |
|---|---:|
| Semilla | 20261013 |
| Pasos generados | 10.000 |
| Warm-up | 300 |
| Predicciones secuenciales | 9.699 |
| MAE persistencia | 0.555982 |
| MAE modelo recursivo | 0.500769 |
| MAE selector | 0.489519 |
| Mejora del selector vs persistencia | +11.954% |
| Cambios de modo | 233 |
| Rollbacks | 0 |
| Pasos adaptativos | 5.526 |
| Eventos CER | 333 |
| Cadena CER | Verificada |

**Fuente:** `CEUNIA_OMEGA_v8.py`  
**SHA-256 del código:** `2bf67bdf445a9ffa4721d3fca1a6a8dd4930a3f0b84f842316583b361132ae4b`  
**SHA-256 histórico de predicciones:** `56829f3efaddf4b26c084a0ea8d0902ecb5976d70f59ebc01173b188f46e95ee`  
**Reejecución:** COMPLETED; el CSV de predicciones generado volvió a producir el mismo SHA-256 histórico.

### Validación EFT reejecutada

**Estado:** `PASS`, 6/6 puertas:
- Einstein-temporal: secuencia y alineación causal.
- Fibonacci-estructural: recurrencia y controles numéricos.
- Tesla-señal: diagnósticos FFT.
- Integridad de la cadena CER.
- Manifiesto SHA-256: 6/6 entradas.
- Detección controlada de manipulación.

La tríada EFT es un harness de QA diseñado para estos artefactos. No es una teoría unificada atribuible a Einstein, Fibonacci y Tesla.

**Límite esencial:** la serie es sintética y deliberadamente no estacionaria. La mejora valida el funcionamiento de la mecánica adaptativa y de selección en ese escenario, no superioridad predictiva en datos reales, causalidad, conciencia ni rendimiento comercial.

## 2. Resultados históricos favorables pendientes de reproducción

| Experimento | Resultado histórico reportado | Estado actual | Recuperación prioritaria |
|---|---|---|---|
| PA-Watch Ω6 | MAE 0.2293 vs 0.3000; +23.58%; N=7.200 OOS | `REPORTED_UNREPRODUCED` | código, datos, protocolo y definición de baseline |
| CEUNICIO-64 | +10.8275%; p=0.00005; 64 configuraciones/clusters | `REPORTED_UNREPRODUCED` | métrica exacta, semillas, dataset y control de multiplicidad |
| Ω-CROSS-UTAT FULL | +5.788% | `REPORTED_UNREPRODUCED` | versión FULL, dataset y evaluación OOS |
| Ω-COEVOLVE v2.4.2 | +3.0639%; p=0.04132; OOS | `REPORTED_UNREPRODUCED` | folds, linaje de datos, leakage y métrica |
| Untitled130 | +2.3217%; 29/32 semillas mejores | `KNOWN_VALIDATION_RISK` | auditar doble llamada a `decide()`; congelar protocolo |
| Ω-REAL v2 | +0.3939% OOS | `REPORTED_UNREPRODUCED` | commit, datos originales y métrica exacta |

Los porcentajes corresponden a experimentos y métricas diferentes. No deben ordenarse como si fueran directamente comparables ni sumarse.

## 3. Evidencia neutral o desfavorable que se conserva

- Ω-REAL actual: −0.058%; p=0.747; no se observó mejora OOS.
- Poterciador v1.1: 0% de ganancia; resultado neutral.
- Ω-SMC v2.1: sin ganancia incremental atribuible a Punto Albedrío.
- Untitled130: resultado favorable reportado, pero con riesgo de validación pendiente.

Estos casos permanecen en el registro interno de aprendizaje y control; no se borran ni se convierten en éxitos.

## 4. Orden de recuperación

1. **PA-Watch Ω6:** mayor prioridad de recuperación por tamaño de muestra OOS y efecto comunicado; primero verificar qué parte corresponde al benchmark y cuál al efecto incremental de PA.
2. **CEUNICIO-64:** recuperar protocolo completo y examinar multiplicidad de las 64 configuraciones.
3. **Ω-COEVOLVE v2.4.2:** verificar folds, selección y fuga de datos.
4. **Ω-CROSS-UTAT FULL:** reconstruir la versión FULL y su evaluación OOS.
5. **Untitled130:** resolver primero el riesgo de doble llamada a `decide()`.
6. **Ω-REAL v2:** recuperar datos, commit y definición de la mejora.

La prioridad ordena el trabajo, no la credibilidad estadística.

## 5. Puerta de promoción de evidencia

Un resultado histórico solo podrá pasar a `REPRODUCED` cuando se conserven:
- commit y código exactos;
- dataset original o fuente/versionado verificable;
- partición temporal y protocolo;
- baseline, métrica y dirección de mejora;
- semillas y dependencias;
- logs y artefactos;
- hashes;
- reproducción sin cambios al protocolo original;
- discrepancias, límites y resultados negativos.

La validación independiente será un nivel posterior y separado.

## 6. Relación con CEUNIA sobre CEUNIA

Este registro alimenta PCIAE:
- intención de recuperar: no es acción;
- recuperación y ejecución: acción documentada;
- métrica observada: resultado;
- código, CSV, CER, reporte y hashes: evidencia;
- reproducción local: verificación interna reproducible, no validación externa.

**Principio:** preservar lo favorable, conservar lo desfavorable y promover únicamente aquello que la evidencia permita sostener.
