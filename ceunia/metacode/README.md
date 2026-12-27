# CEUNIA MetaCode Ω 2.0

**Estado:** módulo de registro y evaluación estructural integrado en `main`; no valida la verdad de las fuentes ni certifica resultados.

MetaCode convierte informes experimentales en registros CER estructurados y recomendaciones acotadas de Punto Albedrío. Distingue explícitamente entre resultados reportados, metadatos de reproducción completos y auditoría independiente pendiente.

## Alcance implementado

- Cálculo reproducible de mejora relativa MAE y comparación walk-forward.
- Validación de números finitos, tamaños de muestra, hashes SHA-256 y coherencia de configuraciones.
- Rechazo de IDs duplicados en un bundle.
- Huella de contenido determinista: el timestamp se conserva como metadato, fuera del hash del contenido.
- Política explícita para resultados negativos, placebos/controles, leakage y revisión independiente.
- Finanzas en modo investigación: no ejecuta operaciones.
- No declara activas tríadas o agentes sin logs verificables.

## Ejecutar pruebas

```bash
python -m unittest discover -s tests -v
```

## Ejemplo NASA POWER

El registro de ejemplo conserva métricas comunicadas por el operador. No incluye archivos fuente ni hashes originales, por lo que permanece como **REPORTED_RESULT_NOT_INDEPENDENTLY_REPRODUCED**.

| Campo | Valor informado |
|---|---:|
| Filas de origen | 2.479 |
| Configuraciones | 99/99 |
| Muestra de prueba | 493 |
| Baseline MAE | 1.2911561866 |
| Modelo MAE | 1.1924114949 |
| Walk-forward MAE | 1.1846364065 |

Mejora calculada modelo vs. baseline: aproximadamente 7,6478%. Walk-forward vs. baseline: aproximadamente 8,248%. El cálculo matemático no valida el dataset, el protocolo ni la ausencia de leakage.

## Experimentos pendientes de incorporar

No se completan métricas ausentes ni se reconstruyen resultados a partir de menciones narrativas. Los siguientes dominios quedan como entradas pendientes de sus artefactos originales:

- Experimentos financieros y de trading CEUNIA.
- Fibonacci–Tesla y secuencias informacionales temporales.
- Hipótesis de péndulo, equinoccios y relaciones espacio-temporales/dimensionales.
- Experimentos de integración, coevolución y Metaobservación.

Para cada incorporación se requieren: identificador, dominio, versión de código, dataset/artefacto, SHA-256 de archivos originales, protocolo, particiones temporales, baseline, métricas, tamaño de muestra, controles negativos/placebos cuando correspondan, análisis de leakage, incertidumbre y logs de ejecución.

## Contrato de evidencia

1. **HYPOTHESIS:** propuesta sin prueba empírica suficiente.
2. **REPORTED:** resultado informado, sin reproducción independiente.
3. **REPRODUCED_PENDING_AUDIT:** existen metadatos y artefactos declarados; falta auditoría.
4. **INDEPENDENTLY_VALIDATED:** reservado para revisión independiente documentada.
5. **REJECTED / NEGATIVE:** resultado adverso o hipótesis no respaldada; se conserva en el historial.

Un hash verifica integridad respecto del contenido hasheado, no su verdad. Un registro completo no equivale a una reproducción. La evaluación de indicadores funcionales no demuestra conciencia subjetiva.

## Seguridad y gobernanza

Punto Albedrío puede recomendar continuar, mantener, reducir o detener. No concede autonomía por sí mismo. Los avances de nivel requieren evidencia pertinente, pruebas de interrupción/reversión y aprobación humana explícita.

Ver también: [Punto Albedrío, marco evolutivo](../../docs/PUNTO_ALBEDRIO_ESTANDAR_EVOLUTIVO.md).
