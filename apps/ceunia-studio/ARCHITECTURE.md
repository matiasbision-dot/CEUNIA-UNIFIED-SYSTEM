# CEUNIA Studio Ω — Arquitectura de plataforma

**Documento:** STUDIO-ARCH-001  
**Versión objetivo:** 0.2  
**Estado:** propuesta de arquitectura; no implica que los servicios descritos estén implementados.  
**Principio:** una identidad de plataforma, un núcleo evolutivo compartido, múltiples interfaces y conectividad explícita.

## 1. Propósito

CEUNIA Studio es la puerta de entrada operativa al ecosistema CEUNIA. Debe permitir observar, registrar, evaluar, decidir y aprender con trazabilidad, sin confundir un prototipo local con un servicio de producción ni una métrica conductual con una afirmación de conciencia subjetiva.

Studio no debe convertirse en un callejón tecnológico. La primera aplicación se construye como una interfaz modular que pueda migrar gradualmente desde almacenamiento local hacia un CORE con API y persistencia de servidor, sin perder los registros exportables ni la semántica de los eventos.

## 2. Arquitectura objetivo

    Personas / dispositivos
            |
    CEUNIA Studio (PWA) ─── futuras interfaces: móvil, web, realidad mixta
            |
    CEUNIA API (contrato versionado)
            |
    CEUNIA CORE Ω
      ├── Identidad y contexto
      ├── Memoria Viva (consentida, exportable y gobernable)
      ├── Estado y observación
      ├── Simulación y evaluación
      ├── Punto Albedrío
      ├── Aprendizaje y métricas
      └── Trazabilidad / CER
            |
    Adaptadores de capacidades
      ├── MCP: herramientas y fuentes externas
      ├── INTER-IA: agentes bajo contratos explícitos
      ├── OneClick: solicitudes y operaciones supervisadas
      └── BIO-Ω / otros laboratorios: espacios aislados de experimentación

    GUARDIÁN Ω: controles transversales de acceso, integridad,
    procedencia, minimización de datos y auditoría.

### Separación de responsabilidades

- **Studio (PWA):** interfaz, accesibilidad, navegación, captura y visualización. No guarda secretos ni credenciales de servicios externos.
- **CORE Ω:** reglas de dominio y coordinación. No depende de una pantalla específica.
- **API:** contrato estable y versionado entre interfaces y CORE.
- **MCP:** protocolo de interoperabilidad para exponer herramientas y recursos a modelos o clientes compatibles. No sustituye a la API de dominio, la autenticación ni las políticas de autorización.
- **GUARDIÁN Ω:** políticas aplicadas en servidor y registradas; la interfaz no es una frontera de seguridad.
- **CER:** formato de evidencia portable con cadena de hashes. Un hash local no demuestra por sí solo autoría, hora confiable ni ocurrencia real.

## 3. Ciclo evolutivo

El flujo de referencia es:

**Estado → Observación → Memoria → Simulación → Evaluación → Punto Albedrío → Decisión → Acción autorizada → Medición → Aprendizaje → Evolución**

Punto Albedrío es transversal. Hace observable la trayectoria y permite recomendar continuar, cambiar, esperar o detenerse. No ejecuta por sí mismo acciones externas, no concede permisos y no debe sesgar el sistema a intervenir. La decisión y la autorización pertenecen al actor habilitado.

Registrar también la opción de conservar el estado sin intervenir. La inacción deliberada es un resultado válido y medible.

## 4. Módulos de Studio

| Módulo | Alcance de interfaz | Condición para considerarlo operativo |
|---|---|---|
| CORE / Observación | Captura de hechos, contexto, fuente y confianza | Validación, persistencia y exportación probadas |
| Punto Albedrío | Alternativas, riesgo, evidencia, fundamento y decisión | Registro auditable; ninguna ejecución implícita |
| Evolution Audit | Indicadores, filtros, comparaciones e importación | Métricas definidas, denominadores visibles y datos reproducibles |
| INTER-IA | Registro y evaluación de pruebas entre agentes | Sandbox, contratos de capacidad, límites y consentimiento |
| OneClick | Captura y seguimiento de solicitudes | Operador responsable, confirmación, idempotencia y conciliación antes de operaciones reales |
| CER | Exportación, verificación y procedencia | Esquema versionado, validación y límites declarados |
| Memoria Viva | Contexto persistente gobernado por el usuario | Consentimiento, acceso, corrección, exportación y borrado efectivo |
| Metaobservador | Vista transversal de estado, incertidumbre y decisiones | Fuentes, reglas y límites explicables |

En la versión local actual, INTER-IA y OneClick son registros/simulaciones, no conexiones externas ni operaciones comerciales. La memoria se limita al almacenamiento del navegador.

## 5. Contratos de datos mínimos

Cada evento debe conservar como mínimo:

- schema_version
- event_id único
- event_type
- occurred_at declarado por el cliente y claramente diferenciado de una marca temporal confiable del servidor
- actor y contexto de autorización, cuando existan
- payload validado según el tipo de evento
- source y clasificación de evidencia
- previous_hash y hash, cuando se use cadena CER

Los eventos deben ser append-only en el registro de evidencia. Las correcciones se representan con eventos compensatorios, no reescribiendo silenciosamente el historial. Nunca incluir secretos, tokens ni datos personales innecesarios en eventos o exportaciones.

## 6. Seguridad y privacidad por diseño

1. Denegar por defecto; permisos mínimos por usuario, módulo y herramienta.
2. Secretos únicamente en infraestructura de servidor; nunca en JavaScript de la PWA.
3. Validación de entrada y autorización en el servidor, no solo en la interfaz.
4. Aislar agentes y herramientas externas; límites de tiempo, recursos y capacidades.
5. Confirmación humana antes de pagos, comunicaciones, compras, despachos o acciones irreversibles.
6. Idempotencia y registro de resultado para operaciones que puedan repetirse.
7. Minimización, retención definida, exportación y eliminación verificable de datos personales.
8. Separar datos de prueba, datos reales y laboratorios experimentales.
9. No presentar SHA-256 como certificación de identidad, autoría o tiempo confiable sin anclaje y verificación externos.
10. Ante corrupción o fallo de persistencia, fallar de forma segura y preservar el último estado legible.

## 7. Secuencia de implementación

### Fase A — Studio local robusto
- PWA accesible y adaptable a móvil.
- Navegación modular y estados de carga, vacío y error.
- Persistencia local protegida frente a escrituras concurrentes dentro de una pestaña.
- Exportación e importación con esquema versionado.
- Verificación CER y pruebas automatizadas.
- Avisos visibles sobre límites de almacenamiento y privacidad.

### Fase B — CORE y API
- Servicio independiente de la interfaz.
- Contratos OpenAPI versionados.
- Persistencia de servidor con migraciones y copias de seguridad.
- Identidad, autenticación, autorización y auditoría.
- Sincronización con resolución explícita de conflictos.

### Fase C — MCP y conectores
- Servidor MCP separado del núcleo de dominio.
- Catálogo de herramientas con esquemas, permisos y límites.
- Credenciales de servidor y registro de llamadas.
- Simulación primero; habilitación progresiva de herramientas reales.

### Fase D — Ecosistema
- INTER-IA en sandbox.
- OneClick con operador y confirmación explícita.
- BIO-Ω como laboratorio aislado y preregistrado.
- Interfaces de realidad mixta y Club Social Albedrío, sin acoplarlas al núcleo.

## 8. Criterios de aceptación de la plataforma

- La PWA se instala y funciona en Android y escritorio mediante HTTPS.
- La navegación principal funciona con teclado y lector de pantalla.
- Ningún error de almacenamiento borra o reemplaza registros previos.
- Exportar y reimportar conserva el contenido y la versión del esquema.
- La verificación detecta alteraciones, eventos faltantes y ruptura de secuencia.
- Cada métrica muestra definición, fuente, periodo y denominador.
- Punto Albedrío admite continuar, cambiar, esperar, detener y conservar sin intervención.
- Ninguna herramienta externa se ejecuta sin autorización válida y registro.
- Los tests se ejecutan en CI; el despliegue se verifica por separado.
- La publicación se considera completa solo después de confirmar el sitio desplegado y probar la URL pública.

## 9. Estado conocido al redactar

- La PWA inicial existe en apps/ceunia-studio/.
- La versión inicial usa localStorage; no tiene backend, autenticación, sincronización ni IA externa.
- Existe un workflow de GitHub Actions para publicar en Pages.
- GitHub Pages todavía informa has_pages: false; por tanto, no se declara publicación activa.
- El PR #67 propone endurecer la persistencia local y permanece abierto con estado de CI action_required; sus pruebas declaradas en la descripción del PR requieren ejecución verificable en GitHub antes de considerarse aprobadas en CI.

## 10. Regla de evolución

Cada ampliación debe preservar compatibilidad, trazabilidad y capacidad de volver a una versión estable. No sumar módulos por cantidad: priorizar utilidad demostrable, calidad de evidencia, seguridad, accesibilidad y capacidad de elegir cuándo intervenir y cuándo conservar.
