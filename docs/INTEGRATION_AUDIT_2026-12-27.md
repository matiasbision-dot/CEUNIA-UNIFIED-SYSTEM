# CEUNIA Ω — Auditoría de integración y plan de cierre v1.0

**Fecha de corte:** 2026-12-27  
**Tipo:** auditoría documental + inspección estática de repositorios públicos  
**Repositorio rector:** `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`  
**Commit base inspeccionado:** `7b91e053e6e157e3b3a2e43c931c5c40b24ea3b3`  
**Alcance:** cinco repositorios públicos identificados bajo `matiasbision-dot`.

> Este documento registra evidencia observable en GitHub. No afirma que se hayan ejecutado localmente las suites de pruebas, desplegado servicios ni verificado integraciones externas. Los estados se clasifican como documentado, código localizado, probado en CI, desplegado o no demostrado. No se infiere un estado superior a la evidencia disponible.

## 1. Dictamen ejecutivo

CEUNIA dispone de un repositorio rector con arquitectura extensa, módulos Python, documentación de contratos, pruebas unitarias y workflows de GitHub Actions. La rama `main` incluye una iteración reciente de persistencia de Neogénesis Ω³ sobre Memoria Viva y el ledger Ω12.

La principal brecha no es la ausencia de conceptos: es la falta de evidencia uniforme de integración entre el repositorio rector y los cuatro repositorios especializados. Los repositorios laterales no deben tratarse como subsistemas operativos hasta que expongan contratos, pruebas, versiones compatibles y resultados de integración reproducibles.

**Dictamen:** arquitectura y desarrollo identificables; integración global y operación productiva no demostradas en esta auditoría.

## 2. Inventario y estado comprobado

| Repositorio | Evidencia observada | Estado prudente | Brecha principal |
|---|---|---|---|
| [CEUNIA Unified System](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM) | README, módulos `core/`, `ceunia/`, `docs/`, `tests/` y workflows | Núcleo documental y técnico; código y pruebas presentes | Ejecutar CI sobre HEAD exacto y publicar matriz de integración |
| [Ceunia](https://github.com/matiasbision-dot/Ceunia) | README histórico + implementación corregida `ceunia_369.py` y tests | Experimento sintético; corrección causal integrada en `main` | El bloque histórico del README conserva el defecto; usar el módulo corregido |
| [Ceunia.-Core](https://github.com/matiasbision-dot/Ceunia.-Core) | README declara MVP modular; raíz con README, directorio `ceunia/` y requirements | MVP declarado; contenido interno requiere revisión de contratos | Pruebas, interfaces y conexión demostrable con el núcleo |
| [ceunia-riaas](https://github.com/matiasbision-dot/ceunia-riaas) | README describe Risk Intelligence API; raíz observada con README | Línea documental/conceptual | Implementación de API, pruebas y evaluación de drift no acreditadas |
| [Ceunia_router](https://github.com/matiasbision-dot/Ceunia_router) | `app.py` tiene 1 byte; requirements declara FastAPI, Uvicorn, OpenAI, Anthropic y NumPy | Esqueleto no funcional | Implementar router o mantenerlo explícitamente archivado como placeholder |

Los tamaños de repositorio son metadatos variables de GitHub y no se usan como indicador de madurez.

## 3. Evidencia técnica del repositorio rector

### 3.1 Neogénesis Ω³ y persistencia

El commit `7b91e053e6e157e3b3a2e43c931c5c40b24ea3b3` (2026-12-26 23:50:13 UTC) incorpora persistencia del runtime, recuperación de eventos y revisión de candidatos sobre Memoria Viva y el ledger Ω12.

La especificación `docs/CEUNIA_NEOGENESIS_PERSISTENCE_OMEGA3.md` describe:
- escritura durable antes de incorporar el evento a la cadena en memoria;
- recuperación con verificación de integridad, secuencia y hashes;
- candidatos persistidos como no promovidos y no ejecutados;
- uso de una instancia compartida de `LivingMemoryEngine`.

Límites expresos pendientes: concurrencia multiproceso, locking, fault injection, redacción y replay parcial, cifrado, ACL, backups, hardening y revisión de seguridad independiente. La propia especificación indica que el puente tipado con el entrypoint MVP `CEUNIAEngine` sigue pendiente.

### 3.2 Memoria verificable Ω12

La especificación documenta SQLite, hashes SHA-256, cadena secuencial, verificación local y manifiestos. También reconoce que:
- el hash chain no equivale a firma digital ni timestamp confiable;
- un administrador privilegiado podría reescribir la base y recalcular la cadena;
- la redacción a nivel de aplicación no prueba borrado físico en páginas SQLite, WAL, backups o medios;
- hacen falta controles externos y revisión del diseño de retención.

**Conclusión:** prototipo de integridad local; no presentarlo como ledger inmutable independiente.

### 3.3 META-COHERENCIA Ω

La especificación v1.0 define evaluación multidimensional sin score global y deja explícito que el kernel no concede permisos, no bloquea acciones externas y no demuestra verdad, éxito ni conciencia subjetiva. Las referencias de evidencia son identificadores aportados por el sistema llamador y no se verifican automáticamente.

**Conclusión:** contrato y kernel inicial; la garantía de autorización debe residir en el ejecutor y sus controles.

### 3.4 Pruebas y automatización

La raíz contiene una suite amplia en `tests/` y workflows en `.github/workflows/`, incluidos flujos para memoria, coherencia, contratos de conectores, calidad de integración, Neogénesis y ONECLICK.

**Evidencia CI del commit base `7b91e053`:** se observaron siete check-runs completados con conclusión `success`. Esto acredita esos siete checks concretos, no necesariamente la ejecución completa de todos los workflows ni la operación productiva. En el PR documental #341, seis workflows terminaron correctamente y dos seguían en ejecución al momento de la consulta; el workflow de pruebas core y el de memoria/runtime aún no tenían conclusión. Estado: **checks parciales aprobados; suite global pendiente de cierre**.

## 4. Hallazgo crítico: prototipo 3-6-9

En [Ceunia/README.md](https://github.com/matiasbision-dot/Ceunia/blob/main/README.md), `FeatureEngine.compute()` devuelve nueve características:
1. retorno de un minuto;
2. retorno de escala;
3. volatilidad de escala;
4. volumen medio de escala;
5. spread;
6–9. cuatro variables estacionales.

Sin embargo, `TradingEngine.__init__()` inicializa `dim = 8`. La multiplicación `x @ self.w` recibe nueve características frente a ocho pesos y falla por incompatibilidad dimensional.

También existe una fuga temporal: el paso `i` calcula las características con datos hasta el cierre `i`, obtiene el retorno realizado del mismo índice `i` y usa ese retorno como objetivo de actualización. La predicción puede incorporar información del período que intenta predecir. Esto invalida cualquier interpretación de rendimiento predictivo obtenida con ese flujo.

**Corrección requerida antes de cualquier benchmark:**
- definir explícitamente el objetivo como retorno futuro `t+1` o posterior;
- generar features exclusivamente con información disponible hasta `t`;
- entrenar/actualizar solo después de observar el objetivo futuro;
- alinear dimensiones mediante una constante derivada del vector, no un número manual;
- agregar pruebas de forma, causalidad temporal y ausencia de look-ahead;
- mantener datos sintéticos y posiciones simuladas; no conectar broker ni fondos.

## 5. Arquitectura de integración objetivo

El repositorio rector mantiene la autoridad de contratos, gobernanza y trazabilidad. Los repositorios especializados implementan capacidades versionadas y no duplican políticas de autorización.

```text
CEUNIA Unified System (contratos, memoria, gobernanza, evidencia)
        |
        +-- Core: interfaces de orquestación y evaluación
        |
        +-- Router: selección de capacidad registrada
        |
        +-- RIAAS: señales de riesgo y drift
        |
        +-- 3-6-9: laboratorio aislado, sin ejecución financiera real
        |
        +-- SER / CER / Ω12: eventos, procedencia e integridad
```

Reglas:
1. Cada adaptador declara identificador, versión, esquema de entrada/salida, capacidades, permisos requeridos, límites, timeout y política de error.
2. El router solo selecciona capacidades registradas y habilitadas.
3. Judge evalúa alternativas; no sustituye controles de seguridad.
4. Punto Albedrío puede recomendar CONTINUE, RECALIBRATE, WAIT, CONSULT o ABSTAIN; no concede autorización.
5. Toda acción externa exige autorización independiente, alcance explícito, presupuesto, idempotencia y evidencia de resultado.
6. Los eventos registran actor, versión, intención, decisión, evidencia, resultado y estado de verificación.
7. Ningún repositorio lateral puede elevar por sí solo un estado de candidato a capacidad aprobada.

## 6. Plan de cierre priorizado

| Prioridad | Entregable | Criterio de aceptación |
|---|---|---|
| P0 | Verificar CI del commit exacto del núcleo | Enlaces y conclusión por workflow/commit; fallos registrados |
| P0 | Corregir 3-6-9 | Tests de dimensión y causalidad temporal pasan; ningún look-ahead |
| P0 | Router funcional o placeholder explícito | Contrato tipado, registro allowlist, timeout, fallback, límites y tests |
| P1 | Contrato común Core ↔ Unified System | Esquemas versionados y pruebas de contrato en ambos sentidos |
| P1 | RIAAS mínimo ejecutable | API, fixtures reproducibles, métricas de falsos positivos/negativos y drift |
| P1 | Pruebas de integración cruzada | Tests que ejecutan el contrato real entre módulos, no solo mocks |
| P2 | Hardening Ω12/runtime | ACL, cifrado, backups/restauración, locking, revocación y revisión independiente |
| P2 | Staging ONECLICK | Flujo simulado con confirmación explícita; sin pagos reales |
| P2 | Evidencia de despliegue | URL/entorno, versión, healthcheck, fecha, rollback y responsable |

## 7. Puertas de calidad obligatorias

Un componente solo cambia de estado cuando presenta evidencia:
- **Documentado:** especificación identificable y versionada.
- **Implementado:** código presente y contrato ejecutable.
- **Probado:** pruebas reproducibles con resultado asociado a commit.
- **Integrado:** contrato probado entre componentes reales.
- **Desplegado:** entorno identificado y healthcheck comprobado.
- **Operativo:** métricas, alertas, rollback y operación observada durante un período definido.

No usar "validado" para un componente que solo tiene README, mocks o pruebas locales no ejecutadas en CI.

## 8. Registro de decisiones de esta auditoría

- Mantener `CEUNIA-UNIFIED-SYSTEM` como repositorio rector.
- No fusionar los cinco repositorios ni copiar módulos por duplicado.
- Mantener Router como pendiente, no como servicio operativo.
- Mantener RIAAS como línea documental hasta que exista API y suite.
- Mantener 3-6-9 aislado hasta corregir fuga temporal y dimensiones.
- No declarar integración productiva, rentabilidad, seguridad certificada ni conciencia subjetiva.
- Usar PRs pequeños por repositorio y exigir pruebas antes de fusionar.

## 9. Referencias de evidencia

- [Repositorio rector](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM)
- [Commit Neogénesis Ω³](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/commit/7b91e053e6e157e3b3a2e43c931c5c40b24ea3b3)
- [Persistencia Ω³](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/blob/main/docs/CEUNIA_NEOGENESIS_PERSISTENCE_OMEGA3.md)
- [Memoria verificable Ω12](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/blob/main/docs/CEUNIA_OMEGA12_VERIFIABLE_MEMORY.md)
- [META-COHERENCIA Ω v1](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/blob/main/docs/CEUNIA_META_COHERENCE_OMEGA_V1.md)
- [CEUNIA Core](https://github.com/matiasbision-dot/Ceunia.-Core)
- [CEUNIA RIAAS](https://github.com/matiasbision-dot/ceunia-riaas)
- [CEUNIA Router](https://github.com/matiasbision-dot/Ceunia_router)
- [Experimento 3-6-9](https://github.com/matiasbision-dot/Ceunia)

---
**Estado del documento:** auditoría estática con hallazgos y criterios de cierre. No sustituye ejecución de CI, pruebas de seguridad, pruebas de integración ni certificación de producción.


## 10. Acciones correctivas iniciadas

- **Auditoría de integración:** PR [#341](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/341), rama `audit/omega-integration-2026-12-27`. Añade este documento al repositorio rector. Se mantiene como draft hasta que terminen los workflows pendientes y haya revisión.
- **Motor 3-6-9:** PR [#2](https://github.com/matiasbision-dot/Ceunia/pull/2), rama `fix/369-temporal-causality`, fue fusionado mediante squash en `main` con commit `d9d37d00c0f003fdec51adbab2d9a2d22a4957d5`. El workflow propio [CEUNIA 3-6-9 tests](https://github.com/matiasbision-dot/Ceunia/actions/runs/52144785307) terminó `success`. La implementación fija dimensión 9, objetivo causal t→t+1, actualización posterior al resultado y pruebas unitarias.
- El README original del experimento se conserva como material histórico. La implementación corregida está disponible en `Ceunia/ceunia_369.py` y sus pruebas en `Ceunia/tests/test_ceunia_369.py`.

Estas acciones son cambios propuestos en ramas independientes. No alteran `main` ni activan integraciones externas.


**Actualización de validación del PR #341:** sobre el HEAD `fd98665bce8c6f1bcfa40542243288a8e9b54a2a`, cinco workflows completaron correctamente; los workflows de pruebas core y memoria/runtime seguían en ejecución al último sondeo. El PR permanece draft y no se fusiona hasta que los checks pendientes concluyan.
