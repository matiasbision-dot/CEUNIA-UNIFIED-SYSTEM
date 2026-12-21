# CEUNIA Ω3.2: auditoría contextual del benchmark sintético Ω40K

**Fecha:** 21 de diciembre de 2026  
**Fuente:** artifact GitHub Actions `CEUNIA-MetaPotercia-Omega40K-2`, run [50802804716](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/actions/runs/50802804716), artifact ID `17439160357`.  
**SHA-256 del ZIP original:** `651a36a429c11541617e434281fbb1c5ebc2bec10005a401d4a1c59537b072e4`.

## Alcance y método

Se reanalizaron las 40.000 filas de `episode_results.csv`: 4 familias, 2.000 semillas por familia y 5 brazos. Para cada combinación familia × brazo se emparejó cada semilla con su brazo Core correspondiente. Se calculó la ganancia relativa por semilla como `(MAE_Core - MAE_Candidato) / MAE_Core`. Los intervalos del 95% son percentiles de 20.000 remuestreos bootstrap de semillas, con generador y semilla reproducibles (20261221).

La unidad independiente para el bootstrap es la semilla, no cada paso temporal. Cada episodio resume un horizonte OOS de 200 pasos (520 pasos totales; evaluación OOS desde el paso 320). El análisis no convierte los pasos seriales de un episodio en observaciones independientes.

## Hallazgos

- **Delayed coupling:** los cuatro brazos alternativos mejoran Core. MetaPotercia obtiene +25,27% de ganancia relativa media (IC95% [25,08%, 25,46%]); Potercia +16,28%; Potercia+MetaPotercia +18,32%; MetaPotercia+PA +21,50%.
- **Abrupt:** MetaPotercia mejora +0,98%, por debajo del umbral medio del 1% de Ω3.2. Potercia mejora +0,19%, también por debajo. Los brazos combinados empeoran.
- **Smooth:** todos los brazos alternativos empeoran; la fracción de semillas con mejora es prácticamente cero.
- **Nonstationary:** todos los brazos alternativos empeoran; ninguna semilla del conjunto evaluado mejora frente a Core en estos brazos.

La heterogeneidad confirma que no corresponde promover configuraciones globalmente ni extrapolar los buenos resultados de delayed coupling a otros regímenes.

## Resultado de Ω3.2: abstención correcta

El contrato Ω3.2 exige costo incremental, riesgo e inercia explícitos. El artifact no contiene mediciones comparables de esas tres variables. Por tanto, se registran como `NOT_MEASURED` y el estado de todos los candidatos es `ABSTAIN_MISSING_GUARDRAILS`. **No se fabricaron ceros ni se forzó una recomendación.** Aunque algunos candidatos superan las puertas estadísticas en delayed coupling, no pueden ser seleccionados hasta completar esos campos y aportar referencias durables.

## Límites

- Datos sintéticos, no datos de producción ni validación externa.
- Los IC describen variación entre semillas dentro de este generador y protocolo; no prueban generalización a sistemas reales.
- La selección de contextos y brazos debe predeclararse en una confirmación independiente y controlar comparaciones múltiples.
- Los proxies de costo, riesgo e inercia requieren definición operacional, medición por brazo y evidencia rastreable.
- Este informe no cambia pesos, asigna recursos, autoriza ni ejecuta acciones.

## Archivos

- `experiments/results/omega32_context_evidence_40k.csv`: resumen reproducible por familia y brazo.
- Fuente original: artifact del run 50802804716, archivo `episode_results.csv`.
- SHA-256 del CSV de salida: `5e4fd77dafcd27ca2b472f578986b46525139230e6588d1d5d5499d751ce596b`.

**Conclusión:** Ω3.2 se comporta como una barrera de promoción conservadora: detecta una oportunidad sintética muy localizada en delayed coupling y se abstiene de promoverla mientras falten guardrails operacionales.
