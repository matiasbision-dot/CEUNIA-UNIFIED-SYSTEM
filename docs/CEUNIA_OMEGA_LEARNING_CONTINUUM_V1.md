# CEUNIA Ω Learning Continuum v1.1 · domain adapters

## Adaptadores de evidencia

### PACR v0.4
`adapt_pacr_v04(report, observed_at=...)` acepta el reporte reproducible del benchmark PACR, comprueba el SHA-256, secuencia de semillas y cadenas de ledger, y normaliza log-loss por semilla para el modelo online y cada brazo adaptativo. Su dominio es clasificación binaria con deriva conceptual; unidad nats; alcance sintético.

### Potercia v2
`adapt_potercia_v2_reports(reports, observed_at=...)` acepta uno o varios reportes de Potercia v2. Comprueba integridad de cada reporte, versión y cortes temporales, orden de semillas, conjunto de brazos y ausencia de solapamiento entre bloques. Puede combinar semillas 0–31 con 32–63 únicamente si el protocolo es equivalente y los bloques no se superponen. Normaliza MAE y MSE por brazo, manteniendo cohortes emparejadas.

### Límites
- Los adaptadores verifican estructura, integridad declarada y compatibilidad de protocolo; no autentican la fuente original del dato.
- Los valores agregados son descriptivos. Los intervalos y correcciones por comparaciones múltiples deben leerse en los informes de origen.
- PACR y Potercia siguen siendo dominios incomparables entre sí. No se crea una puntuación global.
- Evidencia sintética verificada por reproducibilidad se mantiene como `SYNTHETIC_ONLY` en la evaluación. No autoriza promoción.
- La marca de tiempo `observed_at` debe proceder del proceso que importa el artefacto y llevar zona horaria.

## Pruebas
Las pruebas de adaptadores cubren resúmenes por semilla, integridad SHA-256, cohorte emparejada, agregación de bloques disjuntos y rechazo de semillas solapadas o reportes manipulados.
