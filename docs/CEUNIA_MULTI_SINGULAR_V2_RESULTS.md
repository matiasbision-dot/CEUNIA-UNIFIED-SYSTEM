# CEUNIA MULTI-SINGULAR v2.0 — ejecución exploratoria

**Estado:** ejecutado localmente; 6/6 pruebas internas PASS.  
**Fecha:** 2026-12-16.  
**Alcance:** benchmark sintético, cuatro agentes, ocho semillas, 120 ejemplos de entrenamiento y 160 de prueba por semilla.  
**No demuestra:** conciencia, subjetividad, inteligencia general ni utilidad en producción.

## Diseño
Cuatro agentes utilizan vistas de características diferentes: estructura, relaciones, variabilidad y casos límite. Se comparan agentes aislados, colaboración distribuida, ensamble heterogéneo centralizado y ensamble centralizado con presupuesto de ejemplos por agente igualado. Se añade un placebo de etiquetas aleatorias. Se prueban comunicación completa, 75%, 50% y ruido de etiquetas del 10% con comunicación al 75%.

## Resultados

| Comunicación | Ruido | Distribuido | Centralizado con presupuesto igualado | Aislado |
|---:|---:|---:|---:|---:|
| 100% | 0% | 73,59% | 73,59% | 60,78% |
| 75% | 0% | 71,09% | 74,14% | 60,78% |
| 50% | 0% | 68,83% | 67,97% | 60,78% |
| 75% | 10% | 71,09% | 74,14% | 60,78% |

Diferencia distribuido menos centralizado con presupuesto igualado:
- 100%: 0,00 puntos porcentuales; CI bootstrap 95% [0,00; 0,00].
- 75%: -3,05 pp; CI [-6,95; +0,47].
- 50%: +0,86 pp; CI [-2,19; +4,38].
- 75% con 10% de ruido: -3,05 pp; CI [-6,25; 0,00].

La colaboración distribuida supera a los agentes aislados en media en las cuatro condiciones, con diferencias entre +8,05 y +12,81 pp. En cambio, no aparece una ventaja estadísticamente concluyente frente al control centralizado con presupuesto igualado. La equivalencia con comunicación completa es esperable: los agentes reciben toda la evidencia y reproducen el mismo conjunto de modelos.

## Diagnóstico y correcciones de criterio
1. No confundir ganancia frente a aislamiento con emergencia de inteligencia colectiva.
2. Mantener el control centralizado y el presupuesto igualado como comparadores obligatorios.
3. No afirmar superioridad distribuida a partir de ocho semillas.
4. Aumentar semillas, tamaños de muestra y tareas; preregistrar hipótesis y criterios de parada.
5. Incorporar costes reales de comunicación, latencia, privacidad, robustez a evidencia contradictoria y replicación independiente.

## Reproducibilidad
Ejecutar:
`python experiments/ceunia_multi_singular_v2.py --seeds 8 --train 120 --test 160 --output CEUNIA_MULTI_SINGULAR_v2_results.json`

El JSON conserva resultados por condición, intervalos bootstrap, pruebas y hash del payload. La ejecución ampliada debe generar un nuevo artefacto, no sobrescribir esta línea base.

La workflow CI ejecuta además una corrida ampliada de 16 semillas como control de regresión y valida el JSON resultante en el runner. Esa corrida CI no reemplaza ni sobrescribe el artefacto exploratorio de 8 semillas versionado aquí.

**Conclusión:** v2 corrige una debilidad conceptual de v1 al introducir perspectivas diferenciadas y un control centralizado con presupuesto comparable. La colaboración aporta frente al aislamiento, pero todavía no demuestra que distribuir sea mejor que centralizar.