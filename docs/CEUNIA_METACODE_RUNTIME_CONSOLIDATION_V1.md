# CEUNIA Ω | Consolidación MetaCode + Runtime local v1

## Objetivo
Consolidar dos capacidades complementarias:

1. MetaCode Ω 2.0 en ceunia/metacode/evolution.py: valida la estructura de informes experimentales, calcula métricas declaradas, conserva grados de evidencia y produce bundles CER con hash de contenido.
2. Runtime local en core/runtime.py: recibe solicitudes, clasifica tareas, registra metadatos en SQLite, evita reejecuciones duplicadas recientes, observa métricas operativas y aplica HOLD cuando no existe un handler local.

## Integración y límites
- MetaCode evalúa registros de evidencia; el runtime gestiona intake y eventos operativos. No son el mismo motor y no deben confundirse.
- El runtime no llama modelos externos, no ejecuta pagos ni acciones externas y no concede permisos.
- El texto de la tarea no se persiste; el ledger conserva fingerprint SHA-256 y metadatos operativos.
- Los handlers admitidos en esta versión deben ser locales, confiables y sin efectos externos.
- El runtime es de un solo nodo y usa SQLite local; no es un servicio multiusuario ni distribuido.
- Punto Albedrío produce recomendaciones de control; no ejecuta la acción.
- La integración del runtime en la entrada principal del MVP queda separada para evitar reemplazar silenciosamente el comportamiento existente.

## Verificación
La suite general del repositorio ejecuta unittest discover. Esta PR añade pruebas específicas de persistencia, deduplicación, concurrencia, límites de entrada y modo fail-closed. El workflow de CI del repositorio debe ejecutarlas en el commit de esta PR.

## Uso local
    python -m unittest tests.test_runtime -v
    python -m examples.ceunia_runtime

## Estado epistemológico
La ejecución de tests valida el comportamiento de software cubierto por esos tests. No demuestra eficacia en producción, conciencia subjetiva, autonomía ni conexión con proveedores externos.