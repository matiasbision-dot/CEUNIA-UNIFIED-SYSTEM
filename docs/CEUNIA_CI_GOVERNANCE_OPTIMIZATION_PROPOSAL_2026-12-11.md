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
