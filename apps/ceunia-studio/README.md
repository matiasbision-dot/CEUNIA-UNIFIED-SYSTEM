# CEUNIA Studio Ω — MVP 0.2.1

Aplicación web progresiva estática para probar el flujo operativo CEUNIA. Esta versión continúa siendo un prototipo local, sin backend.

## Módulos disponibles

- **CORE / Observación:** registro de observaciones en almacenamiento local.
- **Punto Albedrío:** evaluación explícita de continuar, cambiar, esperar, detener o conservar sin intervenir. Registra si la evaluación fue iniciada por una persona o por una IA; no ejecuta acciones externas.
- **Evolution Audit:** indicadores descriptivos e importación CSV con validación y escritura por lote.
- **INTER-IA:** registro de pruebas de agentes, sin conexión a agentes externos.
- **OneClick:** captura local de solicitudes de prueba, sin despacho, pagos ni proveedores.
- **CER:** exportación JSON y cadena SHA-256 verificable localmente.
- **Estado de conexión:** informa si el dispositivo está online u offline; no implica sincronización.

## Ejecutar

Servir esta carpeta mediante HTTP/HTTPS. Para probar localmente se puede usar un servidor estático. El service worker requiere un contexto seguro (HTTPS o localhost).

## Persistencia, privacidad y límites

Los datos quedan en localStorage del navegador y en este dispositivo/origen. No hay autenticación, sincronización, servidor, IA conectada, pagos ni ejecución comercial. Borrar los datos del navegador puede eliminarlos. No cargar información sensible.

Las escrituras se serializan dentro de cada pestaña y, cuando el navegador ofrece Web Locks, también entre pestañas del mismo origen. Antes de anexar eventos se relee el estado almacenado y se verifica la cadena completa. Los cambios válidos realizados desde otra pestaña actualizan la vista abierta mediante el evento `storage`. En navegadores sin Web Locks no se garantiza la coordinación de escrituras simultáneas entre pestañas. Las importaciones CSV se validan y se guardan como un único lote. Si no se pueden leer los registros o la cadena falla la verificación, las escrituras se bloquean para proteger los datos. Si otra pestaña elimina la clave de almacenamiento o ejecuta `localStorage.clear()`, las pestañas abiertas detectan la eliminación, conservan su vista en memoria y entran en modo de protección; no convierten la ausencia de datos en un registro vacío ni reconstruyen datos automáticamente. La revisión y recuperación deben hacerse manualmente desde una copia verificada. Esto no reemplaza copias de seguridad.

La cadena SHA-256 permite detectar alteraciones dentro del paquete verificado. Por sí sola no demuestra autoría, identidad, fecha confiable ni que un evento haya ocurrido.

## CSV

Cabeceras admitidas: subject, domain, detail, confidence, evidence. Se requiere subject o detail. Se admiten campos entre comillas y saltos de línea dentro de campos entrecomillados.

## Verificación funcional pendiente

Antes de presentar esta versión como lista para demo, ejecutar en dos pestañas del mismo origen:

1. **Anexado concurrente con Web Locks:** crear eventos casi simultáneos desde ambas pestañas; confirmar que no se pierdan eventos y que la cadena completa verifique.
2. **Sin Web Locks:** repetir en un navegador/contexto sin `navigator.locks`; documentar que no existe garantía de exclusión mutua entre pestañas y evitar escrituras simultáneas.
3. **Eliminación externa:** con registros visibles, ejecutar `localStorage.removeItem("ceunia.studio.events.v1")` y luego repetir con `localStorage.clear()` desde la otra pestaña; confirmar aviso, conservación de la vista en memoria y bloqueo de nuevas escrituras.
4. **Integridad:** alterar un registro o introducir JSON ilegible; confirmar que se bloquean las escrituras y que el contenido almacenado no se reescribe automáticamente.
5. **Cambio válido:** anexar un evento válido desde la otra pestaña; confirmar actualización y verificación de la vista.

Estas pruebas aún no se consideran ejecutadas por el hecho de estar documentadas.

## Próximas etapas

1. Pruebas funcionales automatizadas de la PWA y revisión de accesibilidad.
2. CORE como servicio independiente y API versionada.
3. Persistencia de servidor, autenticación, permisos y copias de seguridad.
4. Sincronización y resolución de conflictos.
5. MCP como capa de interoperabilidad con herramientas bajo permisos explícitos.
6. Conectores INTER-IA en sandbox.
7. Piloto OneClick supervisado con consentimiento, confirmación, idempotencia y conciliación.
8. Auditoría de seguridad y despliegue verificado.

**Estado:** prototipo experimental 0.2.1. Preparado para revisión/publicación de demostración, no para producción. No presentar como certificación ni producto de producción.
