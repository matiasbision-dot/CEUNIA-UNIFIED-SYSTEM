# CEUNIA Temporal Opportunity Cycle Ω v1.0

**Estado:** implementación local ejecutable sobre snapshots JSON exportados de Living Graph.  
**No es:** sincronización en tiempo real, predicción del futuro, persistencia remota ni autorización de acciones.

## Propósito

Convertir un snapshot de conocimiento en un ciclo temporal auditable:

- **Pasado:** fecha declarada del snapshot, hash SHA-256 del contenido y commit fuente.
- **Presente:** instante de observación explícito, normalizado a UTC, y métricas estructurales.
- **Futuro:** hipótesis ordenadas por Idea Engine Ω, con razones, referencias, score heurístico y estado de Punto Albedrío.
- **Aprendizaje:** cada ciclo es un artefacto JSON separado e inmutable por convención; ciclos posteriores pueden compararse sin sobrescribir los anteriores.

## Ejecución

1. En Living Graph Ω, exportar el grafo completo como JSON.
2. Ejecutar desde la raíz del repositorio:

```bash
PYTHONPATH=. python -m ceunia.integration.temporal_opportunity_cycle \
  --input ./exports/ceunia-living-graph.json \
  --output ./cycles/ceunia-cycle-001.json \
  --source-commit 8efd55edce760a481bbdf32975c3dae05f49289b \
  --observed-at-utc 2026-12-20T04:00:00Z \
  --top-k 20
```

El timestamp de observación se exige explícitamente. No se confunde la fecha declarada por el navegador con una fuente de tiempo independiente. El comando no sobrescribe salidas existentes.

## Contrato de seguridad y gobernanza

- No modifica el snapshot de origen.
- No agrega nodos ni aristas aceptadas al grafo.
- Cada evento generado valida su hash y referencias.
- Las propuestas conservan `status=proposed` y `point_albedrio=REVIEW_REQUIRED`.
- `execution_authorized=false`; no se ejecutan acciones externas.
- La confianza es heurística, no una probabilidad calibrada.
- Un hash acredita integridad del contenido, no verdad, autoría ni fecha confiable.
- El espacio futuro contiene posibilidades clasificadas, no predicciones garantizadas.

## Siguiente puerta evolutiva

La siguiente fase podrá comparar ciclos sucesivos, registrar decisiones humanas y resultados observados, y medir qué señales anticiparon oportunidades útiles. La sincronización automática navegador-backend requerirá un servicio autenticado, persistencia durable, control de acceso, backups, idempotencia y auditoría antes de habilitarse.
