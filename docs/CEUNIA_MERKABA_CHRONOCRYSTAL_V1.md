# CEUNIA Ω | MERKABÁ–CHRONOCRYSTAL v1.0
## Especificación ejecutable y protocolo de validación

**Estado:** prototipo inicial propuesto en rama independiente. No equivale a integración en producción ni a validación empírica.

## 1. Propósito
Integrar cuatro capas: Merkabá como modelo estructural de dos flujos complementarios (metáfora organizativa, no campo físico); CHRONOCRYSTAL como análisis temporal descriptivo; Punto Albedrío como gate consultivo; y CER como trazabilidad. El hash acredita integridad del contenido registrado, no verdad ni autoría por sí solo.

## 2. Flujo doble
**Recepción:** source → observe → validate → normalize → remember → interpret.
Entradas: mediciones, eventos, contexto, unidad, timestamp, calibración y procedencia. Salidas: observación tipada, calidad, incertidumbre y referencia de memoria.

**Proyección:** interpret → simulate → compare → PA → authorize → act → measure.
Entradas: estado observado, baseline, alternativas y límites. Salidas: recomendación, abstención o acción explícitamente autorizada.
Los flujos comparten estado y trazabilidad, pero una simulación nunca se convierte en medición.

## 3. CHRONOCRYSTAL: primera versión computable
El kernel calcula cantidad de observaciones, media, varianza poblacional, autocorrelación por rezago, rezago dominante por autocorrelación positiva máxima y tasa de recurrencia dentro de una tolerancia explícita.
No infiere causalidad, periodicidad física, sincronización entre sistemas ni capacidad predictiva. La autocorrelación descriptiva no prueba un ciclo estable.

Las ventanas 9 y 15 y la secuencia 3–6–9–15–24–39–63 se conservan como hipótesis candidatas. Se comparan contra ventanas de control y baselines, sin selección retrospectiva. El carril binario 1–2–4–8–16–32–64 queda como familia alternativa. Ninguna secuencia se trata como ley natural o financiera.

π y φ se excluyen del kernel inicial hasta definir operadores, hipótesis y pruebas de ablación precisas. No se agregan constantes decorativas al cálculo.

## 4. Punto Albedrío
- Datos ausentes, no finitos o insuficientes → ABSTAIN.
- Calibración inválida o calidad degradada → RECALIBRATE.
- Sin mejora sobre baseline → CONTINUE, manteniendo baseline.
- Mejora observada pero no validada fuera de muestra → CONTINUE con candidato en modo sombra.
- Solo una política separada, autorizada y validada puede habilitar acciones externas.
La recomendación del kernel no concede permisos.

## 5. Experimentos de aceptación
1. Datos constantes: autocorrelación indefinida como null, no cero.
2. Serie corta: rechazar si no alcanza el mínimo.
3. NaN/Inf: error explícito.
4. Señal sintética periódica: autocorrelación refleja el rezago esperado, sin declarar validación física.
5. Ruido blanco sintético: no proclamar periodicidad estable.
6. Comparación de ventanas con particiones temporales y baseline idénticos.
7. Ablación de recepción/proyección, CHRONOCRYSTAL, PA y CER por separado.
8. Modificar un campo de evento debe invalidar el hash verificado.

## 6. Métricas y controles
MAE/RMSE para objetivos y horizontes definidos; Brier/log loss y calibración para probabilidades; falsas alarmas, detección tardía y abstención para alertas; latencia, costo y datos inválidos para operación. Sin leakage temporal, con split cronológico y baseline ingenuo. Reportar resultados positivos, negativos y nulos.

## 7. Aplicaciones
**ZEUNIA sensorial:** datos medidos con unidad, timestamp, sensor, calibración y calidad. Simulación siempre etiquetada como tal. Sin hardware conectado, no hay validación física.
**Finance Ω:** series financieras ajustadas por eventos corporativos, costos y split temporal. El kernel no emite órdenes ni recomendaciones de inversión. Error de pronóstico no equivale a rentabilidad.

## 8. Madurez
M0 especificación; M1 prototipo local y tests; M2 benchmark reproducible contra baseline; M3 validación independiente; M4 piloto autorizado y monitorizado.
**La geometría organiza; el tiempo se mide; PA gobierna la recomendación; CER conserva la traza.**