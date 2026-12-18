# CEUNIA Ω — Addendum de auditoría: protección de `main`

**Fecha:** 2026-12-11  
**PR:** [#51 — Auditoría resolutiva](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/51)  
**Rama de trabajo:** `audit/ceunia-resolutive-audit-2026-12-10`  
**Estado:** documental; no aplicado.

## Hallazgo confirmado

En la consulta actual del objeto de rama `main`, GitHub devuelve:

- `protected: false`
- `protection.enabled: false`
- `required_status_checks.enforcement_level: off`
- lista de contextos requeridos vacía.

La colección de rulesets del repositorio devuelve `[]`.

El endpoint de detalle de protección devolvió HTTP 403 (`Resource not accessible by integration`). Esto limita la inspección de parámetros detallados, pero no altera el estado resumido de rama informado por GitHub.

## Interpretación

Al corte de esta revisión, la rama principal aparece sin protección activa y sin reglasets de repositorio visibles. No se debe confundir esta observación con una auditoría de controles organizacionales o de permisos que la conexión no puede consultar.

## Acción documental

Se incorpora la propuesta [CEUNIA_MAIN_BRANCH_PROTECTION_POLICY_OMEGA.md](CEUNIA_MAIN_BRANCH_PROTECTION_POLICY_OMEGA.md), que especifica una configuración inicial prudente:

- PR obligatorio para integrar a `main`.
- Check requerido del núcleo: `CEUNIA core tests / test`, sujeto a confirmar el nombre exacto en el selector de GitHub.
- Resolución de conversaciones antes de integrar.
- Sin force-push ni eliminación de `main`.
- Cero aprobaciones obligatorias mientras exista un único mantenedor activo; reconsiderar al incorporar un segundo revisor independiente.
- El workflow de despliegue de ONECLICK no se utiliza como check de calidad obligatorio.

El nombre del check se deriva del workflow presente en `main`: `.github/workflows/ceunia-core-tests.yml`, cuyo workflow se denomina `CEUNIA core tests` y cuyo job es `test`. GitHub debe confirmar el contexto exacto al seleccionar el check.

## Límites de la intervención

Esta actualización solo agrega documentación en la rama de auditoría. No cambia la protección, reglasets, permisos, visibilidad, colaboradores, workflows ni configuración del repositorio. No modifica `main`, no fusiona propuestas y no despliega.

La aplicación de la política queda pendiente de una autorización operativa específica y de una conexión con permisos administrativos suficientes.

## Registro de verificación

| Elemento | Resultado |
|---|---|
| Estado resumido de `main` | `protected: false` |
| Protección resumida | `enabled: false` |
| Required status checks | Desactivados / sin contextos |
| Rulesets de repositorio | Colección vacía |
| Detalle de branch protection | 403 por permisos de integración |
| Workflow de pruebas | Presente en `main` |
| Workflow de despliegue ONECLICK | Presente; excluido de checks requeridos |
| Cambios en `main` | Ninguno realizado por esta intervención |
| Cambios de permisos | Ninguno |
| Merge / deploy | Ninguno |

**Dictamen:** la prioridad P0 de gobernanza queda especificada documentalmente. La protección efectiva de `main` sigue pendiente de aplicación y verificación posterior.


## Verificación posterior del CI — 2026-12-11

El workflow del commit `2dc735117268fa240e5bbbe26a37214fbea52f7f` finalizó:

- Run: [48714209367](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/actions/runs/48714209367)
- Workflow: `CEUNIA core tests`
- Evento: `pull_request`
- Estado: `completed`
- Conclusión: `success`
- Rama: `audit/ceunia-resolutive-audit-2026-12-10`
- Base reportada por el run: `main` en `5238a399f2822ccea2820a430eeefbb87aedf9a0`

Esto confirma que el workflow terminó correctamente para ese commit documental. No demuestra validez científica de los experimentos, preparación para producción ni protección activa de la rama.

La consulta de PR #51 mantiene `state=open`, `draft=true` y `merged=false`. La rama principal conserva el SHA indicado por el run. No se realizó merge ni cambio de configuración.
