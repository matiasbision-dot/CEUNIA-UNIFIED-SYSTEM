# CEUNIA Ω — Política propuesta de protección de `main`

**Versión:** 1.0  
**Fecha de inspección:** 2026-12-11  
**Repositorio:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Rama objetivo:** `main`  
**Estado:** propuesta documental; no aplicada.

## 1. Estado comprobado al corte

La consulta de GitHub a `GET /repos/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/branches/main` devolvió:

- `protected: false`
- `protection.enabled: false`
- `required_status_checks.enforcement_level: off`
- `required_status_checks.contexts: []`

La consulta de reglasets del repositorio devolvió una colección vacía (`[]`). La lectura directa del endpoint de protección detallada devolvió 403 por limitación de permisos de la integración; por tanto, el estado anterior se basa en el objeto de rama y la colección de reglasets, no en una lectura del detalle de protección.

**Conclusión acotada:** en la respuesta visible de GitHub, `main` aparece sin protección activa y no hay rulesets de repositorio visibles. No se afirma nada sobre controles organizacionales que la conexión no pueda consultar.

## 2. Objetivo

Evitar cambios directos y accidentales en `main`, exigir que el núcleo de pruebas se ejecute en cada PR y preservar la capacidad de revisión humana sin imponer una aprobación imposible para un repositorio con un único mantenedor activo.

## 3. Configuración inicial recomendada

| Control | Configuración propuesta | Motivo |
|---|---|---|
| Require a pull request before merging | Activado | Evitar cambios directos ordinarios a `main`. |
| Required approvals | 0 inicialmente | El autor de un PR no puede aprobar su propio PR; no bloquear el flujo hasta que exista un segundo revisor autorizado. |
| Require review from Code Owners | Pendiente | Activarlo después de crear y verificar `.github/CODEOWNERS` y responsables reales. |
| Dismiss stale approvals | Activar cuando haya revisores independientes | Evitar que una aprobación antigua sobreviva a cambios sustantivos. |
| Require conversation resolution | Activado | Resolver comentarios de revisión antes de integrar. |
| Require status checks to pass | Activado | Exigir el workflow de pruebas del núcleo. |
| Required check | `CEUNIA core tests / test` | El workflow actual se llama `CEUNIA core tests` y su job se llama `test`. Confirmar el nombre exacto en el selector de GitHub al configurar la regla. |
| Require branches to be up to date | No activar inicialmente | Evitar bloqueos innecesarios mientras se ordenan las ramas encadenadas; reevaluar después. |
| Require linear history | No activar inicialmente | No es necesario para el objetivo mínimo y puede limitar estrategias de integración existentes. |
| Require signed commits | No activar inicialmente | No hay política de firma documentada ni proceso de claves verificado. |
| Allow force pushes | Desactivado | Preservar la historia y la trazabilidad. |
| Allow deletions | Desactivado | Evitar eliminación accidental de `main`. |
| Include administrators / enforce for administrators | No imponer en la primera etapa | Mantener una vía de recuperación administrativa controlada; revisar después de probar la política. |
| Bypass list | Vacía inicialmente | No crear excepciones nominales sin una necesidad documentada. |

### Comprobación del workflow requerido

El archivo `.github/workflows/ceunia-core-tests.yml` en `main` declara:

- Workflow: `CEUNIA core tests`
- Job: `test`
- Disparadores: `push` a `main`, `pull_request` hacia `main` y ejecución manual.
- Acciones de solo lectura para `contents`.
- Compilación Python, suite `unittest`, demos sandbox y benchmarks sintéticos.

El contexto esperado suele mostrarse como `CEUNIA core tests / test`, pero el nombre final debe seleccionarse desde la lista de checks que GitHub presenta al editar la protección. No se debe escribir a mano un contexto no observado.

El workflow `Deploy OneClick demo to GitHub Pages` no debe ser un check requerido para fusionar código: es un despliegue, no una prueba. Su activación en `main` debe seguir separada del criterio de calidad de CI.

## 4. Secuencia de implantación segura

1. Confirmar que el workflow de pruebas termina correctamente en un PR reciente y que el check aparece disponible en el selector de GitHub.
2. Configurar la regla para `main` con PR obligatorio, check de pruebas requerido, resolución de conversaciones, sin force-push y sin eliminación.
3. Mantener aprobaciones requeridas en cero hasta que exista un segundo revisor independiente con acceso y responsabilidad explícitos.
4. Crear `.github/CODEOWNERS` solo después de definir responsables reales; luego evaluar aprobación obligatoria de Code Owners.
5. Probar el flujo con un PR documental de bajo riesgo y verificar que un check fallido bloquea la integración.
6. Revisar la política después de dos ciclos de PR o ante cambios de equipo, workflows o permisos.

## 5. Criterios de Punto Albedrío

No activar una regla si no se conoce su efecto sobre el flujo de integración. Antes de cada cambio, comprobar:

- quién puede proponer, revisar y fusionar;
- si el check requerido se ejecuta en todos los PR relevantes;
- si la política puede bloquear al único mantenedor;
- cómo se recupera un bloqueo accidental;
- qué evidencia deja la configuración y su modificación.

La protección debe reducir errores sin crear una barrera operativa que incentive saltarse el proceso.

## 6. Límites y autorizaciones

Este documento **no aplica** ninguna configuración. No cambia permisos, visibilidad, reglasets, protección de ramas, workflows ni colaboradores. No modifica `main`, no fusiona PR y no despliega.

La aplicación requiere una autorización específica posterior y una conexión con permisos administrativos suficientes. La conexión actual pudo leer el estado resumido de la rama, pero recibió 403 al consultar el detalle del endpoint de protección.

## 7. Dictamen

**Recomendación:** adoptar una protección inicial liviana pero efectiva: PR obligatorio, CI del núcleo requerido, conversaciones resueltas, sin force-push y sin borrado de `main`. Mantener aprobaciones en cero hasta disponer de un segundo revisor independiente. No hacer obligatorio el workflow de despliegue de ONECLICK.

La política debe evolucionar con la estructura real del equipo y la madurez del repositorio, no por acumulación de controles.

---

**Registro:** v1.0 — 2026-12-11. Documento preparado en la rama de auditoría para revisión; sin aplicación operativa.
