# CEUNIA Ω — Auditoría de publicación y experiencia pública

**Fecha de corte:** 16 de diciembre de 2026  
**Repositorio:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Rama:** `main`  
**Commit desplegado:** `1fee0deb4a6ea52a33a1729371d22983c293e207`  
**Workflow:** [Deploy CEUNIA web apps to GitHub Pages](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/actions/runs/49879796431)

## 1. Resultado ejecutivo

El despliegue de GitHub Pages terminó correctamente. Los jobs `validate-site` y `deploy` figuran como `success`. El artefacto se ensambló y el preflight verificó las cuatro rutas de entrada declaradas por el workflow.

**La navegación pública desde un navegador externo no quedó verificada en esta auditoría.** Los intentos de abrir la URL publicada desde el entorno de revisión no obtuvieron una respuesta HTTP utilizable. Por lo tanto, el estado correcto es:

- Integración y pruebas CI: aprobadas en el commit indicado.
- Ensamblado y preflight del sitio: aprobados.
- Job de despliegue de Pages: aprobado.
- Acceso público real, navegación móvil/desktop, service worker y comportamiento offline: pendientes de prueba externa.

URL prevista del sitio:
- ONECLICK: https://matiasbision-dot.github.io/CEUNIA-UNIFIED-SYSTEM/
- CEUNIA Studio: https://matiasbision-dot.github.io/CEUNIA-UNIFIED-SYSTEM/studio/

La existencia de esas rutas en el artefacto y el éxito del job no sustituyen la prueba de apertura desde una red y navegador independientes.

## 2. Evidencia de publicación

El workflow del commit `1fee0deb4a6ea52a33a1729371d22983c293e207` finalizó en estado `completed / success` el 16-12-2026.

Jobs:
- `validate-site`: success. Ensambló el sitio, verificó los entrypoints y subió el artefacto Pages.
- `deploy`: success. Configuró Pages y ejecutó el despliegue.

El workflow verificó la presencia de:
- `_site/index.html`
- `_site/studio/index.html`
- `_site/studio/app.js`
- `_site/studio/styles.css`

## 3. CEUNIA Studio: capacidades comprobadas por inspección de código

La interfaz publicada contiene:

- Registro local de observaciones.
- Registro explícito de decisiones Punto Albedrío, con iniciador, riesgo, calidad de evidencia, decisión y fundamento.
- Importación de observaciones CSV.
- Exportación JSON y paquete CER.
- Verificación local de una cadena de eventos con SHA-256 y enlace al hash anterior.
- Registro de pruebas de agentes sin conexión a agentes externos.
- Simulación de solicitud ONECLICK sin envío a comercios ni pagos.
- Aviso de estado de conectividad del navegador.

### Límites actuales que deben comunicarse

- Los registros se almacenan en `localStorage` del navegador y dispositivo utilizados.
- No existe persistencia de servidor, autenticación, gestión multiusuario ni sincronización entre dispositivos.
- El usuario debe exportar y custodiar sus respaldos; borrar datos del navegador o cambiar de perfil/dispositivo puede dejar los registros inaccesibles.
- La cadena SHA-256 ayuda a detectar alteraciones en el conjunto registrado, pero no demuestra por sí sola identidad, autoría, veracidad ni fecha confiable.
- La importación CSV no garantiza calidad ni corrección semántica de los datos.
- El formulario INTER-IA registra pruebas; no conecta modelos o agentes externos.
- ONECLICK continúa en modo demostrativo: no consulta proveedores, no confirma disponibilidad y no procesa pedidos ni pagos.

## 4. Clasificación de madurez

| Capacidad | Estado defendible |
|---|---|
| Repositorio y workflows | Publicados; CI aprobada en el commit indicado |
| CEUNIA Studio | Prototipo web funcional según inspección de código; falta prueba de navegador independiente |
| Registro de eventos y PA | Implementado en almacenamiento local |
| Exportación CER/JSON | Implementada |
| Verificación SHA-256 | Implementada localmente, con límites declarados |
| Importación CSV | Implementada; calidad de datos requiere revisión |
| INTER-IA | Interfaz de registro de pruebas; sin orquestación externa conectada |
| ONECLICK | Demostración de solicitud; sin proveedores ni pagos reales |
| Backend, autenticación y multiusuario | Pendientes |
| Validación independiente de autoría/tiempo | Pendiente |

## 5. Pruebas de aceptación aún necesarias

1. Abrir ambas URLs desde una red externa y confirmar respuesta HTTP correcta.
2. Recorrer las seis pestañas de Studio en Chrome Android y en un navegador desktop.
3. Registrar una observación y una decisión PA; recargar y confirmar persistencia en el mismo perfil.
4. Exportar JSON/CER, importar una muestra CSV y verificar la cadena.
5. Confirmar que un perfil de navegador diferente no ve los registros locales del primero.
6. Revisar consola, rutas de assets, manifest y alcance del service worker.
7. Probar modo offline y recuperación al volver a estar online.
8. Verificar accesibilidad básica: navegación por teclado, contraste, etiquetas y mensajes de error.

No se deben ingresar datos personales sensibles, credenciales, información financiera ni datos comerciales confidenciales en esta versión pública.

## 6. Decisión de producto

La primera oferta comercial defendible es un **piloto asistido de CEUNIA Studio para registro de observaciones, decisiones y evidencia de un proceso interno**, con datos sintéticos o anonimizados y un único operador/dispositivo.

No se recomienda comercializar todavía CEUNIA Studio como SaaS multiusuario, CEUNIA INTER-IA como orquestador conectado ni ONECLICK como plataforma transaccional. Esas capacidades requieren backend, seguridad, integraciones y validaciones adicionales.

## 7. Próximo gate

Antes de presentar Studio como herramienta de uso público estable:
- completar las pruebas de aceptación de la sección 5;
- publicar un aviso visible de almacenamiento local y limitaciones;
- preparar una guía de exportación y respaldo;
- obtener feedback de al menos un piloto controlado;
- registrar incidencias y decisiones con su evidencia.

**Criterio rector:** desplegado no significa validado en uso real; prototipo no significa servicio productivo.