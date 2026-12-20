# CEUNIA Studio Ω — MVP 0.2.0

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

Las escrituras se serializan dentro de la pestaña. Las importaciones CSV se validan y se guardan como un único lote para evitar importaciones parciales por errores de almacenamiento. Si no se pueden leer los registros existentes, las escrituras se bloquean para protegerlos. Esto no coordina escrituras simultáneas entre varias pestañas y no reemplaza copias de seguridad.

La cadena SHA-256 permite detectar alteraciones dentro del paquete verificado. Por sí sola no demuestra autoría, identidad, fecha confiable ni que un evento haya ocurrido.

## CSV

Cabeceras admitidas: subject, domain, detail, confidence, evidence. Se requiere subject o detail. Se admiten campos entre comillas y saltos de línea dentro de campos entrecomillados.

## Evolution Audit: resumen descriptivo v0.3

El módulo calcula localmente conteos de observaciones, asuntos únicos/repetidos, completitud de evidencia y detalle, niveles de confianza y distribución por dominio/tipo de evidencia. Permite exportar un resumen JSON sin incluir el texto de las observaciones. Los indicadores son descriptivos: no constituyen un score de calidad, no infieren causalidad y no verifican la verdad de las fuentes.

Pruebas automatizadas: `node --test apps/ceunia-studio/tests/*.test.cjs`.

## Próximas etapas

1. Pruebas funcionales automatizadas de la PWA y revisión de accesibilidad.
2. CORE como servicio independiente y API versionada.
3. Persistencia de servidor, autenticación, permisos y copias de seguridad.
4. Sincronización y resolución de conflictos.
5. MCP como capa de interoperabilidad con herramientas bajo permisos explícitos.
6. Conectores INTER-IA en sandbox.
7. Piloto OneClick supervisado con consentimiento, confirmación, idempotencia y conciliación.
8. Auditoría de seguridad y despliegue verificado.

**Estado:** prototipo experimental. No presentar como certificación ni producto de producción.


## Publicación web estática

La publicación en GitHub Pages sirve esta carpeta bajo `/studio/` como **demo pública estática**. El alojamiento HTTPS no convierte el MVP en un servicio productivo: no existe backend, autenticación, sincronización, IA conectada, pagos ni ejecución de acciones externas. No ingresar información sensible ni datos reales de clientes. Antes de un piloto transaccional se requieren API versionada, identidad y permisos, persistencia respaldada, observabilidad, seguridad, gestión de incidentes, pruebas E2E y aceptación explícita de cada operación.
