# CEUNIA CI y gobernanza: propuesta de optimización

**Estado:** propuesta documentada, pendiente de revisión.  
**Alcance de este PR:** documentación únicamente. No modifica `main`, workflows existentes, reglas de protección ni configuración del repositorio.

## 1. Línea de base inspeccionada

En `main`, el workflow `.github/workflows/ceunia-core-tests.yml`:

- se ejecuta ante `push` a `main`, `pull_request` hacia `main` y `workflow_dispatch`;
- declara `permissions: contents: read`;
- agrupa ejecuciones con `concurrency` y cancela la ejecución anterior del mismo grupo;
- usa Ubuntu, Python 3.11 y un límite de 15 minutos;
- compila fuentes, ejecuta `unittest discover -s tests -v`, demos ONECLICK y dos experimentos sintéticos;
- publica dos artefactos de resultados.

El archivo actual usa `actions/checkout@v4`, `actions/setup-python@v5` y `actions/upload-artifact@v4`. Este documento no presupone que una versión sea inválida: propone revisar compatibilidad, mantenimiento y fijación por SHA antes de actualizar.

## 2. Diagnóstico

El workflow reúne pruebas de plataforma, demostraciones comerciales sandbox y experimentos. Esa concentración aumenta el tiempo de feedback y hace que cambios de un dominio disparen trabajo de otros dominios.

La optimización debe preservar una ruta integral reproducible. Separar workflows no debe permitir que una PR relevante evite las pruebas del componente afectado ni que una integración llegue a `main` sin validación suficiente.

## 3. Arquitectura objetivo por etapas

1. **CI Core:** compilación y pruebas unitarias del runtime, memoria, permisos y Punto Albedrío.
2. **CI Social:** pruebas específicas de actores, consentimiento, elegibilidad y espacios del Club Social Albedrío.
3. **CI ONECLICK:** contratos de intención, preparación de propuestas, confirmación humana, idempotencia y límites sandbox.
4. **CI Experiments:** experimentos deterministas y protocolos de replicación, aislados de las pruebas rápidas del núcleo.
5. **CI Integration:** suite completa sobre PR de integración y antes de promover cambios a `main`.

La separación debe hacerse de forma incremental. Primero inventariar rutas y dependencias reales; luego mover una familia de pruebas por vez; finalmente comparar cobertura y resultados antes/después.

## 4. Reglas técnicas propuestas

- Mantener permisos mínimos por workflow y por job. No conceder `contents: write` si no existe una necesidad explícita.
- Mantener `timeout-minutes` en todos los jobs.
- Usar grupos `concurrency` estables y cancelar ejecuciones redundantes de PR, sin cancelar despliegues o procesos que deban completarse.
- Añadir `paths`/ `paths-ignore` solo después de mapear dependencias; evitar filtros que omitan pruebas necesarias.
- Normalizar versiones de acciones tras comprobar compatibilidad. Para endurecimiento de supply chain, fijar acciones de terceros a SHA completo y documentar la actualización de esos SHA.
- Separar pruebas rápidas de benchmarks largos; publicar artefactos con nombres únicos y fallar si falta un resultado requerido.
- Conservar semillas, configuración, versión de Python, commit, métricas y resultados negativos de los experimentos.
- No usar resultados sintéticos como evidencia de operación comercial o validación externa.

## 5. Secuencia de implementación

| Fase | Trabajo | Criterio de salida |
|---|---|---|
| A | Inventario de workflows, pruebas, rutas y dependencias entre PR | Matriz de cobertura revisada |
| B | Extraer CI Core sin reducir cobertura | Mismas pruebas relevantes pasan en CI nuevo |
| C | Extraer Social y ONECLICK | Cada cambio activa sus pruebas y la integración completa |
| D | Aislar experimentos y replicaciones | Reproducibilidad y artefactos verificables |
| E | Endurecer acciones, permisos, concurrencia y filtros | Revisión de seguridad y matriz de triggers |
| F | Proponer protección de `main` | Reglas y checks obligatorios definidos y aprobados |

## 6. Criterios de aceptación para cambios futuros

- La suite integral sigue disponible y pasa.
- Cada archivo de código queda cubierto por al menos un workflow aplicable.
- Los filtros de rutas se prueban con cambios representativos y no omiten dependencias.
- Los experimentos conservan baseline, seeds, protocolo y resultados negativos.
- Los artefactos contienen commit SHA y metadatos suficientes para reproducirlos.
- Ningún workflow obtiene permisos de escritura sin justificación.
- No se cambia la protección de `main` sin una aprobación separada.

## 7. Riesgos y decisiones abiertas

- Los PR simultáneos que modifican el workflow central pueden producir conflictos; la migración debe evitar reescrituras paralelas de ese archivo.
- Algunas pruebas comparten módulos y fixtures. La separación por carpeta no basta para inferir independencia.
- Fijar acciones por SHA reduce exposición a cambios de tags, pero requiere un proceso de actualización mantenido.
- Con un único mantenedor, conviene exigir checks obligatorios y revisión explícita sin crear una regla de aprobación imposible de satisfacer.

## 8. Fuera de alcance

Este PR no fusiona otros PR, no cambia ramas existentes, no modifica `main`, no activa protección de ramas, no habilita despliegues y no declara validación científica ni operación en producción.

**Principio operativo:** integrar antes que multiplicar; validar antes que promover; trazar antes que declarar evolución.


## 9. Resultado de la primera auditoría de dependencias (11-12-2026)

La revisión del grafo de PR y workflows identificó estos puntos concretos:

| Área | Hallazgo | Tratamiento propuesto |
|---|---|---|
| Runtime / Social | PR #53 depende del runtime incorporado por PR #52; su base corresponde al SHA de runtime. | Mantener el orden de dependencia. No integrar Social antes de Runtime. |
| Social / Club | La revisión de PR #53 detectó un camino de entrada a espacios públicos que requiere verificar elegibilidad del actor IA en todos los puntos de acceso. | Corregir y probar el gate antes de promover el Club. |
| ONECLICK | PR #54 incorpora pruebas de movilidad sandbox, no una conexión real con Uber ni con proveedores comerciales. | Mantener etiquetado sandbox y separar el dominio de sus pruebas. |
| Experimentos | PR #44 y #45 comparten rutas de Potercia y pruebas; #45 debe tratarse como replicación sobre una base estable, no como implementación paralela. | Definir secuencia prototipo → replicación y preservar baseline/semillas. |
| Workflows | PR #44, #48, #50, #52 y #54 modifican el workflow central. | Evitar merges simultáneos de cambios sobre el mismo archivo; migrar en pasos controlados. |
| LIBÉLULA | Ω12 (#55) depende de Ω11 (#49); ambos tienen workflows separados y sus ejecuciones reportadas fueron exitosas. | Mantener Ω11 como antecedente y Ω12 como evolución evaluable, sin borrar resultados negativos. |
| Ω38 | La rama protocol/ceunia-omega38-gap-engine no presenta diferencias respecto de Ω37 en la comparación inspeccionada. | No contar Ω38 como avance funcional nuevo hasta que exista un diff verificable. |

### Verificación CI del propio PR #59

El commit `ab9b39c1383c2d6e6b8725cde32e9b549fa5e75e` ejecutó el workflow **CEUNIA core tests** (#308) con conclusión **success**. El job `test` completó compilación, suite unitaria, demostraciones ONECLICK, demostraciones económicas, dos protocolos sintéticos y publicación de ambos artefactos.

Esta aprobación demuestra que la documentación añadida no rompe el workflow actual. No demuestra que la arquitectura CI propuesta ya esté implementada ni valida científicamente los experimentos.

### Próximo cambio de código recomendado

El primer cambio ejecutable debe ser pequeño y medible: separar el conjunto rápido de pruebas de núcleo sin eliminar ni reducir la suite integral existente. Antes de editar el workflow, hay que cerrar el mapa de módulos y pruebas compartidas y resolver la elegibilidad del Club como una corrección funcional independiente. La migración CI no debe ocultar ni posponer ese defecto.


## 10. Auditoría integral de repositorios, notificaciones y CI (11-12-2026)

### Alcance y método

Se consultaron los repositorios CEUNIA accesibles mediante la instalación de GitHub, el estado de PR/issues/branches y una muestra de 100 ejecuciones recientes de Actions en `CEUNIA-UNIFIED-SYSTEM`. Gmail permitió localizar notificaciones de GitHub. La búsqueda de correo está limitada por paginación y filtros: no equivale a leer todo el buzón ni todas las notificaciones históricas.

### Inventario de repositorios

| Repositorio | Última actualización reportada | PR abiertos | Issues abiertos | Actions recientes |
|---|---:|---:|---:|---:|
| `CEUNIA-UNIFIED-SYSTEM` | 2026-11-12 | 50 | 0 | Sí |
| `Ceunia` | 2026-07-13 | 0 | 0 | Sin ejecuciones recientes |
| `Ceunia.-Core` | 2026-07-02 | 0 | 0 | Sin ejecuciones recientes |
| `Ceunia_router` | 2026-07-01 | 0 | 0 | Sin ejecuciones recientes |
| `ceunia-riaas` | 2026-05-05 | 0 | 0 | Sin ejecuciones recientes |

Los cuatro repositorios auxiliares no muestran PR/issues abiertos ni ejecuciones recientes en la consulta. Esto no demuestra que estén obsoletos o vacíos: requiere inventario de código, dependencias, README, releases, secrets y uso antes de decidir archivarlos o integrarlos.

### Estado de PR y ramas en CEUNIA-UNIFIED-SYSTEM

- 50 PR abiertos: 45 en borrador y 5 listos para revisión.
- Ninguno tiene revisores solicitados.
- 32 PR apuntan directamente a `main`; los restantes dependen de ramas intermedias. La cadena protocol Ω6–Ω19 y las dependencias Runtime → Social / LIBÉLULA Ω11 → Ω12 requieren orden explícito.
- Los PR #1–#8 conservan propuestas antiguas; #1, #3, #4, #5, #6 y #8 requieren revalidación de relevancia, conflictos funcionales y estado de CI antes de cualquier promoción.
- Las ramas consultadas, incluida `main`, aparecen sin protección. El endpoint de repositorio informa `main` como rama por defecto. No se modificó ninguna regla.

**Riesgo principal:** 50 PR simultáneos sin revisión asignada y con múltiples bases encadenadas dificultan saber qué constituye la línea integrada y qué es solo una propuesta. No se debe resolver fusionando en lote.

### CI: muestra de 100 ejecuciones recientes

| Resultado | Cantidad |
|---|---:|
| Éxito | 75 |
| Fallo | 10 |
| Cancelación | 15 |

Las fallas visibles corresponden a iteraciones corregidas posteriormente en las ramas inspeccionadas:

- E-CG Ω #61: ejecución posterior exitosa en SHA `6be62d6`.
- INTER-IA #60: ejecución posterior exitosa en SHA `af2cd42`.
- Territorial Ω2 #58: ejecuciones posteriores exitosas en SHA `340fd9b`.
- LIBÉLULA Ω12 #55: ejecución posterior exitosa en SHA `bac3b1f`.
- ONECLICK #54: ejecución posterior exitosa en SHA `2dd7dfe`.
- MetaPotercia #48, Neogénesis #50, Neohénesis #46, Potercia #44, Untitled130 #41, replicación #45, Ω11 piloto humano #20 y MetaCode #7 también muestran ejecuciones exitosas posteriores a fallas o cancelaciones previas.

El resultado agregado no mide la salud de una única versión: mezcla ramas, commits y workflows. Debe leerse como historial de iteración, no como una tasa de confiabilidad de producción. En la consulta de `main`, las ejecuciones recientes disponibles llegan al 2026-12-01 y fueron exitosas; no se observó una ejecución posterior sobre el SHA actual de `main`.

### Gmail y señales externas

- La búsqueda de Gmail devolvió una estimación de 68 notificaciones no leídas del repositorio principal y 4.605 relacionadas con `flyctl`; el buzón total devolvió una estimación de 10.000+ no leídos. Se inspeccionaron notificaciones recientes y relevantes, no todo el contenido histórico.
- Los avisos de fallas de CI son históricos; los resultados actuales de las ramas indicadas muestran recuperaciones posteriores.
- Fly.io fusionó cambios de autenticación MCP por defecto (#5935) y deprecación del servidor MCP local (#5988); también cerró la solicitud de inspector local read-only (#5973) mediante #5975. Son señales de diseño, no una obligación de migrar CEUNIA a Fly.io.
- Los patrones transferibles son: autenticación por defecto, modo read-only por defecto, secretos fuera de argumentos/listados, inspección sin ejecutar código y trazas de fallas tipadas.

### Prioridades resolutivas

1. **Gobernanza de integración:** definir una matriz PR → base → dependencia → workflow → evidencia. Revisar en lotes pequeños; no fusionar PR antiguos solo por estar listos.
2. **Protección de main:** proponer ruleset con checks obligatorios, bloqueo de force-push/deletion y revisión adecuada a un mantenedor. Requiere aprobación explícita antes de activar.
3. **CI Core:** separar pruebas rápidas de experimentos y mantener una suite integral de integración. Añadir cobertura por rutas solo después de mapear dependencias.
4. **Seguridad SYNERGY:** mantener MCP read-only por defecto, autenticación, redacción de secretos, inspección estática y aprobación ligada al plan exacto antes de efectos externos.
5. **Datos de usuarios/sistemas:** establecer consentimiento por finalidad, minimización, clasificación, retención, revocación y trazabilidad antes de reutilizar datos para analítica o mejora de modelos.
6. **Repositorios auxiliares:** hacer inventario técnico antes de consolidar, archivar o declarar redundancia.

### Límites y gobernanza

Esta auditoría es una fotografía de APIs y notificaciones consultadas el 11-12-2026. No se marcaron correos como leídos, no se archivaron notificaciones, no se cambiaron permisos, no se activó protección de ramas y no se fusionó ningún PR. Las notificaciones externas se usan como señales de ingeniería, no como especificaciones vinculantes.

**Criterio:** menos PR simultáneos, más integración verificable; menos permisos implícitos, más consentimiento y trazabilidad.
