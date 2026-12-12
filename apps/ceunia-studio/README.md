# CEUNIA Studio Ω — MVP 0.1.0

Aplicación web progresiva estática para probar el flujo operativo CEUNIA sin backend.

## Módulos
- CORE: registro de observaciones en almacenamiento local.
- Punto Albedrío: registro explícito de continuar / cambiar / esperar / detener, con riesgo, calidad de evidencia y fundamento.
- Evolution Audit: indicadores descriptivos e importación CSV.
- INTER-IA: registro de pruebas de agentes, sin conexión a agentes externos.
- OneClick: captura local de solicitudes de prueba, sin despacho, pagos ni proveedores.
- CER: exportación JSON y cadena SHA-256 verificable.

## Ejecutar
Abrir index.html en un navegador moderno. Para PWA y service worker, servir la carpeta por HTTP/HTTPS. Puede publicarse como subdirectorio cuando el despliegue del repositorio lo incorpore.

## Privacidad y límites
Los datos quedan en localStorage del navegador. No hay autenticación, sincronización, servidor, IA conectada, pago ni ejecución comercial. Borrar datos del navegador puede eliminarlos. El hash encadenado detecta cambios en el paquete exportado, pero no demuestra autoría, fecha confiable ni que un evento haya ocurrido. No cargar información sensible.

Las escrituras se serializan dentro de la pestaña para conservar el orden de la cadena. Si el almacenamiento no se puede leer o guardar, la interfaz informa el problema y no reemplaza los registros existentes; los datos dañados no se reparan automáticamente. Esto no coordina escrituras simultáneas desde varias pestañas ni reemplaza una copia de seguridad.

## CSV
Cabeceras recomendadas: subject,domain,detail,confidence,evidence. Los campos con comas pueden ir entre comillas dobles.

## Próximas etapas
1. Tests funcionales automatizados y revisión de accesibilidad.
2. API FastAPI + SQLite/PostgreSQL, autenticación y permisos.
3. Sincronización y almacenamiento de evidencias con backup.
4. Conectores INTER-IA con sandbox y contratos de capacidades.
5. Piloto OneClick supervisado, con consentimiento, confirmación, idempotencia y conciliación.
6. Auditoría de seguridad y despliegue de producción.

Estado: prototipo experimental. No presentar como certificación ni producto de producción.