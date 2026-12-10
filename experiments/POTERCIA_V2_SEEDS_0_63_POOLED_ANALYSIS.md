# Potercia v2 · análisis combinado de semillas 0–63

**Estado:** análisis exploratorio de datos sintéticos. No es evidencia de eficacia en sistemas reales.  
**Comparador:** Core. **Métrica primaria:** MAE OOS por semilla.  
**Diseño:** dos bloques disjuntos de 32 semillas (0–31 y 32–63), misma implementación, pesos, ventanas, candidatos y cortes temporales. El segundo bloque se ejecutó sin reajustar hiperparámetros.

## Procedencia

- Bloque inicial: semillas 0–31; resultado SHA-256 `7b0ae513b50a7ea227f48ff2f90efc68a13d7b104acda05876e064b059e63feb`.
- Replicación independiente: semillas 32–63; resultado SHA-256 `169891b1bf8616a35c0c9688b5e18e7414a02b8070bc18a8baa6b0514b12ce3f`.
- Cada bloque: 32 semillas, 720 observaciones, entrenamiento hasta 360, validación hasta 520 y 200 observaciones OOS por semilla.
- Análisis combinado: 64 diferencias emparejadas por brazo, uniendo exclusivamente las listas `per_seed` de ambos reportes.
- Intervalos: aproximación normal sobre las 64 diferencias emparejadas. Corrección Bonferroni familiar del 95% para los tres contrastes primarios contra Core, con z=2.3939797998.

## Resultados combinados

La diferencia se define como MAE del brazo menos MAE de Core. Valores negativos favorecen al brazo experimental.

| Brazo vs Core | Diferencia MAE media | Cambio relativo aprox. | Gana / pierde | IC 95% Bonferroni |
|---|---:|---:|---:|---:|
| Core + Potercia | +0.00007862 | +0.1006% | 31 / 33 | [-0.00020856, +0.00036580] |
| Core + MetaPotercia | -0.00027677 | -0.3541% | 41 / 23 | [-0.00050263, -0.00005092] |
| Core + Potercia + MetaPotercia | -0.00030495 | -0.3902% | 38 / 26 | [-0.00061105, +0.00000115] |

## Interpretación

1. **MetaPotercia aislada es la señal más consistente:** en el conjunto combinado de 64 semillas, su diferencia emparejada favorece a Core+MetaPotercia y el intervalo familiar corregido queda por debajo de cero.
2. **Potercia aislada no muestra una mejora:** la diferencia media es ligeramente desfavorable y el intervalo incluye cero.
3. **La combinación de ambas señales no supera el criterio familiar corregido:** el intervalo ajustado roza e incluye cero. No debe proclamarse como ganadora confirmada.
4. El tamaño del efecto de MetaPotercia es pequeño. La significación estadística en este generador no demuestra utilidad práctica ni transferencia a otros dominios.

## Decisión de Punto Albedrío

**Continuar con MetaPotercia como hipótesis prioritaria, no como integración productiva.** Mantener Potercia como factor separado y no asumir que combinar señales mejora el resultado.

Siguiente experimento recomendado:
- nuevo generador sintético con dinámica distinta y familias adicionales;
- semillas preregistradas y congeladas;
- baseline Core, Core+MetaPotercia, Core+Potercia y combinación;
- métricas primarias y corrección múltiple definidas antes de ejecutar;
- prueba de transferencia totalmente reservada;
- análisis de sensibilidad a pesos y ventanas, separado del experimento confirmatorio.

## Límite de la conclusión

Los resultados muestran que, bajo este generador y protocolo, MetaPotercia cambia decisiones y presenta una reducción pequeña pero consistente del MAE OOS en 64 semillas. No prueban que MetaPotercia mejore modelos reales, aprendizaje humano, conciencia, ni desempeño en datos del mundo real. La siguiente validación debe cambiar el generador y conservar el protocolo antes de considerar cualquier adopción.
