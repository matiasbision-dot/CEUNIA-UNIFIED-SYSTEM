# CEUNIA Ω12 — Concurrencia del ledger

## Corrección

La lectura del último hash y la escritura del nuevo evento deben pertenecer a una misma transacción de escritura. Antes de esta corrección, `append()` leía el último hash antes de abrir la transacción, por lo que dos conexiones podían calcular su evento contra el mismo predecesor.

Ahora:
- `BEGIN IMMEDIATE` adquiere la reserva de escritura antes de consultar el último hash.
- El evento y su payload se insertan y confirman dentro de esa misma transacción.
- `busy_timeout=30000` y `timeout=30` permiten esperar bloqueos transitorios de SQLite.
- La redacción también comprueba existencia, elimina payload y registra la redacción en una transacción serializada.
- Los errores revierten la transacción únicamente cuando sigue activa.

## Evidencia automatizada

La prueba `test_concurrent_connections_append_a_single_valid_chain` crea 24 conexiones independientes, ejecuta escrituras concurrentes y verifica que los 24 eventos forman una única cadena íntegra.

## Límites

Esto mejora la serialización de escrituras entre conexiones/procesos sobre una misma base SQLite. No convierte SQLite en un servicio distribuido, no resuelve replicación multi-host, backups, cifrado, control de acceso, firmas digitales ni anclaje externo. La prueba de CI debe pasar antes de integrar el cambio.
