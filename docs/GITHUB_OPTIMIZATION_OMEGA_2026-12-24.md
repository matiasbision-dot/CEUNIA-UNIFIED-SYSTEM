# CEUNIA GitHub & Pages — auditoría de estado
## Corte verificable: 24 de diciembre de 2026, 14:30 UTC

**Repositorio:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Rama canónica observada:** `main`  
**HEAD observado:** `8cd1fad2b64627ffc788f3408f8113c0157a5e0c`  
**Último commit de main observado:** 22-12-2026 12:32:29 UTC.  
**Método:** lectura de metadatos, PR, ramas, archivos y ejecuciones de GitHub. No se modificó main durante esta auditoría.

## 1. Inventario del repositorio

| Indicador | Estado observado |
|---|---:|
| PR abiertos | 62 |
| PR en borrador | 54 |
| PR listos para revisión | 8 |
| PR sin actualización durante más de 7 días | 33 |
| PR sin actualización durante más de 14 días | 14 |
| Issues abiertos no-PR | 15 |
| Ramas únicas enumeradas mediante paginación | 316 |
| Workflows en `.github/workflows` | 27 |

Los conteos son una fotografía de la consulta del 24-12-2026 a las 14:30 UTC, después de crear el PR #315. No equivalen a calidad, prioridad ni deuda técnica automáticamente. La edad de una rama o PR no justifica eliminarlo: puede contener procedencia, experimentos o dependencias.

## 2. Estado de CI observado

- PR #314, rama `feature/merkaba-chronocrystal-kernel-v1`, HEAD `ddebcee47c78258cdf7f48787a21ccc312888281`: 8 ejecuciones de workflows de PR observadas en SUCCESS (core, integración, benchmarks sintéticos, Metaintelligence, INTER-IA, MCP Ω2, PostHog y connector contracts).
- PR #313, rama `feature/ceunia-zeunia-sensorial-integration-omega1`, HEAD `c85f4e41975d4a15c6c9b7539d3bf157bfc7e042`: 9 ejecuciones observadas en SUCCESS.
- Estos resultados corresponden a esos SHA y a los workflows consultados. No validan hardware, brokers, proveedores, producción ni commits posteriores.
- PR #297 continúa abierto y en borrador; su metadata reportó 53 commits y 19 archivos cambiados, con mergeable=false en la consulta. Requiere reconciliación de base y revisión de seguridad antes de cualquier promoción.

## 3. Hallazgo crítico: publicación GitHub Pages duplicada

En `main` había dos workflows que publicaban artefactos distintos al mismo entorno `github-pages`:

1. `ceunia-public-website.yml` desplegaba el contenido de `site/` y añadía Business Scanner. Su concurrencia usaba el grupo `pages`.
2. `deploy-oneclick-pages.yml` desplegaba ONECLICK, Studio y Living Graph. Su concurrencia usaba `ceunia-pages-production` o grupos derivados por PR.

Ambos podían desplegar independientemente al mismo sitio de Pages sin un único bloqueo compartido. El resultado dependía del último despliegue completado. Además, el sitio principal enlazaba a `oneclick/` y `business-scanner/`, mientras que el workflow secundario copiaba ONECLICK al root del artefacto.

**Resolución propuesta en esta rama:** un único workflow de producción arma un solo artefacto con:
- `site/` en la raíz;
- `ONECLICK/` en `/oneclick/`;
- Studio en `/studio/`;
- Living Graph en `/living-graph/`;
- Business Scanner en `/business-scanner/`.

El workflow secundario queda manual y de validación, sin permisos de Pages ni despliegue. El workflow canónico valida PRs y solo despliega cuando la referencia es `main`; un dispatch manual desde otra rama no publica. La concurrencia de cada PR queda aislada de la cola de producción para que una validación no cancele un deployment real. Esta corrección requiere merge y ejecución posterior para convertirse en publicación efectiva.

## 4. Hallazgos adicionales de las páginas

- `site/index.html` ya declara como canonical la URL `https://matiasbision-dot.github.io/CEUNIA-UNIFIED-SYSTEM/`.
- La portada enlaza a `oneclick/` y `business-scanner/`; se agregan accesos a Studio y Living Graph para que los módulos publicados sean descubribles.
- Se detectó una secuencia literal `\\n` en el bloque de metadatos inicial de la portada; se normaliza el HTML.
- Studio declara expresamente que es un prototipo estático/local, sin backend, autenticación, sincronización ni IA conectada. Esa advertencia debe conservarse en la publicación.
- ONECLICK declara que la demo no realiza pedidos ni cobra. Esa advertencia debe conservarse.
- Living Graph es una app local-first estática; la publicación no debe interpretarse como servicio remoto con backend.

## 5. Límite de verificación de Pages

La integración disponible permitió inspeccionar los workflows y el contenido fuente. No permitió confirmar en esta ejecución el estado de configuración de Pages ni recuperar de forma independiente una respuesta HTTP válida del sitio publicado. Por tanto, este informe no declara que la URL pública esté actualmente desplegada, íntegra o disponible. La verificación posterior al merge debe comprobar el run del workflow canónico, el deployment asociado y las cinco rutas publicadas.

## 6. Gobierno y deuda de integración

- 62 PR abiertos requieren clasificación RESCUE / REBASE / SUPERSEDE / CLOSE con revisión de contenido, dependencia y procedencia.
- No se hizo merge masivo, cierre de PR ni borrado de ramas.
- **C22 fue revalidado por lectura de GitHub API:** está activo sobre la rama por defecto, pero su lista `required_status_checks` está vacía y `strict_required_status_checks_policy=false`. También declara `required_deployments` vacío, restricciones de borrado y non-fast-forward, Code Quality y Copilot Code Review en push y drafts.
- La regla C22 tiene un actor de bypass de tipo Integration, ID `1144995`, con modo `always`. Su identidad y necesidad deben verificarse en GitHub antes de conservar ese bypass.
- La metadata de `main` informa `protected=true`, pero la protección clásica aparece `enabled=false`; el endpoint de protección clásica devolvió 403. C22 no muestra una regla explícita de aprobación humana obligatoria. No se debe asumir que existe una revisión humana requerida.
- **Acción manual recomendada en Settings → Rules → Rulesets → C22:** añadir como required checks los workflows que se ejecutan en todos los PR: `CEUNIA core tests`, `CEUNIA integration quality gates` y `CEUNIA Metaintelligence Unification`. No convertir workflows con filtros de rutas en checks obligatorios globales, porque podrían quedar omitidos en PRs no relacionados.
- Revisar el bypass Integration y configurar aprobación humana obligatoria antes de permitir merges a `main`. La integración disponible solo permitió lectura; no se modificó C22 ni la protección de ramas.
- Priorizar #297 y sus dependencias runtime; mantener #313 y #314 en draft hasta revisar su evidencia, aunque sus workflows consultados estén verdes.
- Consolidar documentación y actualizar el índice canónico; evitar nuevos documentos duplicados.

## 7. Próximas puertas

1. Revisar el diff y CI de esta rama.
2. Fusionar con aprobación humana después de verificar checks del SHA exacto.
3. Confirmar que Pages source está en GitHub Actions y que el entorno `github-pages` limita despliegues a main.
4. Verificar las rutas raíz, `/oneclick/`, `/studio/`, `/living-graph/` y `/business-scanner/`.
5. Configurar required status checks explícitos en C22 y exigir revisión humana.
6. Triage topológico de PR apilados y preservar evidencia histórica.
