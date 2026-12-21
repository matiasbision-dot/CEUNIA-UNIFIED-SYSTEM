# CEUNIA AI Agency — checklist de entrega y validación v1.0

Usar esta lista por proyecto. Marcar cada punto como **Pendiente / En curso / Verificado / No aplica**, con responsable y evidencia. No marcar Verificado sin prueba.

## A. Antes de aceptar
- [ ] Problema y resultado esperado descritos.
- [ ] Patrocinador, responsable del proceso y aprobador identificados.
- [ ] Alcance, exclusiones y dependencias definidos.
- [ ] Datos y sistemas identificados; permiso de acceso confirmado.
- [ ] Clasificación de datos y riesgos documentada.
- [ ] Presupuesto, costes externos y forma de pago acordados.
- [ ] Criterios de aceptación y línea de base acordados.

## B. Diseño
- [ ] Alternativas consideradas, incluida no automatizar.
- [ ] Arquitectura y flujos documentados.
- [ ] Proveedores, modelos y licencias identificados.
- [ ] Contratos de API, esquemas y permisos definidos.
- [ ] Punto Albedrío definido para acciones relevantes.
- [ ] Fallback, escalamiento humano y reversión definidos.
- [ ] Retención, borrado y separación de datos definidos.

## C. Implementación
- [ ] Desarrollo y pruebas separados de producción.
- [ ] Secretos fuera del repositorio y logs.
- [ ] Mínimo privilegio aplicado.
- [ ] Validación de entradas y salidas.
- [ ] Manejo de errores, límites y reintentos.
- [ ] Registro de eventos sin datos sensibles innecesarios.
- [ ] Dependencias y versiones registradas.

## D. Pruebas
- [ ] Casos normales y excepcionales.
- [ ] Pruebas de seguridad y permisos.
- [ ] Pruebas de calidad con conjunto representativo autorizado.
- [ ] Coste, latencia y límites de uso medidos.
- [ ] Fallos de proveedor y desconexión simulados.
- [ ] Escalamiento humano verificado.
- [ ] Exportación y recuperación probadas cuando corresponda.
- [ ] Resultados negativos conservados y analizados.

## E. Aceptación y salida
- [ ] Criterios de aceptación ejecutados.
- [ ] Cliente revisó y aceptó resultados o pendientes.
- [ ] Manual de operación y limitaciones entregados.
- [ ] Responsables de soporte y escalamiento definidos.
- [ ] Plan de rollback y apagado disponible.
- [ ] Accesos revisados y credenciales entregadas por canal seguro.
- [ ] Registro de decisiones y evidencias actualizado.
- [ ] Estado P0/P1/P2/P3/P4 asignado con justificación.

## F. Operación continua
- [ ] KPI con fórmula, fuente, frecuencia y dueño.
- [ ] Monitoreo de disponibilidad, error, coste y calidad.
- [ ] Revisión periódica de permisos y proveedores.
- [ ] Procedimiento de incidentes probado.
- [ ] Retención y borrado ejecutados según acuerdo.
- [ ] Cambios versionados y aprobados.
- [ ] Revisión de resultados y decisión de continuar, modificar o retirar.

## Reglas de evidencia
- Una captura de pantalla demuestra una vista, no necesariamente una operación.
- Un hash aporta integridad del contenido hasheado, no demuestra verdad ni autoría.
- Una prueba sintética no demuestra rendimiento real en producción.
- Una demo no equivale a piloto; un piloto no equivale a producción.
- Un PR abierto no equivale a cambio integrado en main.
- Una propuesta enviada no equivale a venta; una factura emitida no equivale a cobro.
