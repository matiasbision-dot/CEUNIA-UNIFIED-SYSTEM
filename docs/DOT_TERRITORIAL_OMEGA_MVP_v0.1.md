# CEUNIA DOT Territorial Ω · MVP v0.1

**Estado:** prototipo experimental implementado en rama de desarrollo. No desplegado en producción.

## Objetivo
Validar el ciclo permiso explícito → observación geográfica → POI abiertos → memoria local → agentes lógicos → Punto Albedrío → exportación CER.

## Arquitectura
1. Ubicación bajo permiso explícito; celda aproximada de 3 decimales.
2. OpenStreetMap vía Overpass para POI.
3. Observaciones en localStorage, sin servidor ni sincronización.
4. DOT-OBS, DOT-MEM y DOT-PA son módulos lógicos secuenciales, no agentes autónomos.
5. PA recomienda continuar observando o esperar datos. No ejecuta acciones externas.
6. CER exporta JSON con fecha, celda, POI, eventos y limitaciones.

## Interoperabilidad futura
- OGC SensorThings API: sensores y observaciones geoespaciales.
- OGC CityGML 3.0 / CityJSON: modelo semántico urbano y 3D.
- OGC API Connected Systems: sensores, dispositivos y sistemas conectados.
- Overpass: prototipo solamente. Para producción incorporar caché, rate limiting, fuente/instancia estable y atribución OSM.

## Límites
No predice emergencias ni riesgos climáticos; no valida seguridad de lugares; no monitorea ubicación en segundo plano; no integra sensores ni autoridades; no sincroniza memoria; no se ha validado en campo. Los POI pueden ser incompletos o estar desactualizados. No ingresar datos personales.

## Pruebas manuales
1. Abrir por HTTPS o localhost. Verificar que no pide ubicación al cargar.
2. Denegar permiso y comprobar que no consulta Overpass.
3. Conceder permiso y comprobar POI, distancias, celda y mapa.
4. Registrar una observación no sensible.
5. Ejecutar evaluación y verificar que PA no activa acciones externas.
6. Exportar JSON y comprobar campos.
7. Borrar memoria local.

## DOTS-TRIAD Ω siguiente experimento
Comparar A: agentes sin memoria; B: memoria/cooperación; C: memoria/cooperación/PA. Mismos escenarios y recursos, 20 agentes lógicos y 3 celdas. Medir cobertura, tiempo de detección, duplicaciones, falsas alarmas, abstenciones justificadas, costo y trazabilidad. Etiquetar todo resultado sintético como SIMULADO.

## Referencias
- OGC CityGML: https://www.ogc.org/standards/citygml/
- OGC SensorThings: https://www.ogc.org/standards/sensorthings/
- OGC API Connected Systems: https://www.ogc.org/standards/connected-systems/
- OGC Urban Digital Twins: https://docs.ogc.org/dp/24-025.html
- OSM API policy: https://operations.osmfoundation.org/policies/api/
- Niantic Spatial VPS: https://www.nianticspatial.com/docs/ardk/features/lightship_vps/

## Implementación experimental añadida · DOTS-TRIAD Ω

Se incorporó un ejecutor reproducible en `experiments/dots-triad/run.mjs` y pruebas en `experiments/dots-triad/test.mjs`.

Estrategias comparadas sobre el mismo conjunto sintético de observaciones:
- A · `A_NO_MEMORY`: sin deduplicación compartida ni PA.
- B · `B_SHARED_MEMORY`: memoria compartida y deduplicación.
- C · `C_MEMORY_PLUS_PA`: memoria compartida, deduplicación y abstención PA bajo umbral de confianza.

Ejecución local:
```bash
node experiments/dots-triad/run.mjs 20261221 20
node experiments/dots-triad/run.mjs 20261221 20 --json
node experiments/dots-triad/test.mjs
```

El workflow `.github/workflows/dots-triad.yml` ejecuta comprobación sintáctica, reproducibilidad, límites de métricas y ausencia de acciones externas en cada cambio relevante.

**Control metodológico:** las tres estrategias reciben las mismas observaciones sintéticas precomputadas. La semilla y la cantidad de agentes quedan registradas. Los resultados siguen clasificados como simulación, no evidencia de campo. La métrica de cobertura no equivale a capacidad predictiva de emergencias. La comparación permite evaluar el efecto interno de memoria y PA bajo estos supuestos, no generalizar a territorios reales.
