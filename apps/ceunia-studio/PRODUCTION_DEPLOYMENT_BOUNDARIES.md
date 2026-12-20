# CEUNIA Studio | Alcance de publicación y puerta de producción

**Corte:** 20 de diciembre de 2026  
**Rama objetivo:** `main`  
**Destino de publicación:** GitHub Pages, ruta `/studio/`  
**Clasificación:** demo web estática pública, no servicio transaccional productivo.

## Resultado de auditoría

El repositorio contiene una PWA estática con interfaz, lógica cliente, almacenamiento local, importación CSV, exportación CER y pruebas automatizadas de métricas y sintaxis. El workflow `.github/workflows/deploy-oneclick-pages.yml` ensambla `ONECLICK/` en la raíz del sitio y `apps/ceunia-studio/` en `/studio/`, valida los puntos de entrada y publica el artefacto en GitHub Pages cuando el evento no es un pull request.

El workflow de núcleo `ceunia-core-tests.yml` ejecutó en el commit `5e42278eb0612accfd7b791fd584949304902e52` y finalizó con éxito. Sus pasos reportados incluyen pruebas de Evolution Audit, sintaxis JavaScript, compilación Python, suite de pruebas y demostraciones sandbox de ONECLICK. Esto no sustituye una prueba end-to-end en el sitio desplegado.

## Alcance permitido de esta publicación

- Presentar CEUNIA Studio como prototipo experimental.
- Permitir evaluación de interfaz y funciones que operan localmente en el navegador.
- Registrar observaciones y exportar/importar artefactos locales según las capacidades descritas en el README.
- Mostrar claramente límites, privacidad y ausencia de servicios externos.

## Fuera de alcance: no declarar producción transaccional

- No hay backend/API de producción ni autenticación/autorización multiusuario.
- No hay sincronización remota, base de datos gestionada ni copias de seguridad del lado servidor.
- No hay proveedor de IA conectado ni orquestación externa habilitada por esta publicación.
- No hay pagos, cobros, reservas, contratación ni despacho comercial.
- localStorage no es persistencia empresarial ni un registro inmutable.
- SHA-256 local detecta cambios dentro del material verificado, pero no prueba por sí solo autoría, identidad ni fecha confiable.

## Puerta de salida a producción real

| Control | Estado a este corte | Evidencia requerida |
|---|---|---|
| Build/ensamblado estático | Definido en workflow | Job de validación exitoso |
| Pruebas del núcleo | PASS en commit indicado | Run de Actions y jobs |
| Publicación Pages | Workflow configurado; este cambio debe disparar despliegue | Run de deploy exitoso y URL de environment |
| Smoke test HTTPS externo | Pendiente | HTTP 200, carga de recursos, consola sin errores |
| Pruebas E2E navegador/móvil | Pendiente | Suite reproducible |
| Backend/API y persistencia | No implementado | Entorno, migraciones, backups y pruebas |
| Identidad, roles y autorización | No implementado | Matriz de permisos y pruebas negativas |
| Seguridad y privacidad | Parcial/documental | Threat model, revisión, headers, gestión de secretos y datos |
| Observabilidad e incidentes | No implementado | Logs, métricas, alertas, runbooks |
| Recuperación y continuidad | No implementado | RPO/RTO, backup/restore probado |
| Aceptación operativa | Pendiente | Responsable, criterios y piloto supervisado |

## Criterio de publicación

La fusión de este cambio a `main` debe activar el workflow Pages porque modifica `apps/ceunia-studio/**`. La fusión solo autoriza la publicación de la demo estática y no debe describirse como lanzamiento de un servicio transaccional.

El despliegue se considera verificado únicamente cuando GitHub Actions confirma el job `deploy`, se obtiene la URL del environment y una comprobación HTTP/visual independiente confirma que la página y sus recursos cargan correctamente. Si falta cualquiera de esas pruebas, registrar el estado como pendiente.

## Próxima secuencia operativa

1. Fusionar este PR y comprobar el run automático de Pages.
2. Verificar las rutas raíz ONECLICK y `/studio/` mediante HTTPS.
3. Ejecutar smoke tests y pruebas funcionales en móvil y escritorio.
4. Mantener ambas demos rotuladas como prototipos.
5. Diseñar y construir el backend de CEUNIA por separado, con seguridad, persistencia, observabilidad y control humano.
6. Solo después de superar los controles, abrir un piloto productivo limitado con métricas, rollback y responsable operativo.

**Declaración:** publicar una demo no equivale a poner en producción un servicio. CEUNIA conserva esta distinción como condición de trazabilidad y confianza.
