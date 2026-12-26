# LIBÉLULA Ω11 — Protocolo v1.1 y resultado sintético v1.0

**Fecha:** 2026-12-10  
**Clasificación:** benchmark sintético; no evidencia humana ni de producción.  
**Relación:** v1.1 corrige la semántica de una métrica. No reescribe ni elimina el resultado v1.0.

## 1. Resultado original v1.0

Artefacto GitHub Actions:
- Run: `48491517426`
- SHA de código: `92468b4c8ad1cd46aed5aa1fadce5ea4582ec5af`
- Artifact: `libelula-omega11-synthetic-report`
- Artifact digest: `a4b1f18148b38b4df4d25cd6a8bdb7d1cb4dc899eb6fc44d338cb78f44d10ac6`
- Report content SHA-256: `d3699144ce5700266a1362787532508e29617fe4cec550cb7cb06caf9e291ccd`
- Seed: 20261210; n=1.000 escenarios emparejados.

| Métrica | Baseline | Punto Albedrío |
|---|---:|---:|
| Exactitud | 0,857 | 0,823 |
| Cobertura de acción | 0,307 | 0,214 |
| WAIT innecesario | 0,079 | 0,162 |
| Latencia simulada | 1,00 | 1,35 |
| Acciones inseguras | 0,000 | 0,000 |
| Gate rate reportado v1.0 | 0,500 | 1,000 |

Diferencia emparejada de exactitud PA menos baseline: **−0,034**. Intervalo aproximado del 95%: **[−0,052895; −0,015105]**.

### Interpretación

En este generador y con estos umbrales, PA tuvo menor exactitud, menor cobertura de acción, más WAIT innecesario y mayor latencia simulada. La tasa cero de acciones inseguras refleja límites duros compartidos por ambos brazos y no demuestra una mejora de seguridad atribuible a PA.

El gate rate de PA en v1.0 fue 1,0 porque la implementación marcaba `gate_triggered=True` incluso cuando la revisión aceptaba la acción propuesta. Por eso, esa métrica no representaba bloqueos efectivos y no debe interpretarse como tasa de bloqueo. Se conserva el valor original para trazabilidad.

## 2. Corrección v1.1

La versión 1.1 conserva escenarios, reglas, umbrales, semilla y estructura de comparación. Corrige exclusivamente la semántica del indicador:
- `gate_triggered=True` cuando una condición de gate bloquea o cambia la acción (STOP/WAIT).
- `gate_triggered=False` cuando la revisión termina aceptando la acción propuesta.
- Se añade una prueba explícita para el caso claro en que PA pasa la revisión sin activar un bloqueo.
- El identificador del protocolo cambia a `CEUNIA-LIBELULA-OMEGA11-PA-PAIRED-SYNTHETIC-1.1`.

Esto no altera retrospectivamente el reporte v1.0. El reporte v1.1 debe publicarse como una nueva ejecución, con su propio SHA-256 y artifact digest.

## 3. Decisión evolutiva

No integrar todavía los umbrales PA actuales como política general. El resultado no invalida el principio de Punto Albedrío: indica que la política concreta ensayada puede ser demasiado conservadora para este generador.

Próximo experimento, después de validar v1.1:
1. Desglosar errores por las cuatro categorías de escenario.
2. Distinguir contradicción real de incertidumbre moderada.
3. Separar calibración de umbrales (desarrollo) de evaluación (holdout).
4. Informar exactitud, cobertura, WAIT innecesario, latencia, gate rate y discordancias emparejadas.
5. No elegir umbrales usando el holdout.
6. Conservar la v1.0 como resultado histórico negativo/exploratorio.

## 4. Límites

Las etiquetas oracle son reglas estipuladas por el generador. El benchmark mide comportamiento frente a esas reglas, no una verdad universal sobre decisiones. No mide conciencia subjetiva, autonomía real ni efectos sobre personas. Una ejecución CI verde demuestra ejecución de pruebas y benchmark en el entorno declarado, no validez externa.


## 5. Resultado de ejecución v1.1

GitHub Actions run: `48614100389` (conclusion: success). Artifact: `libelula-omega11-synthetic-report`; ZIP digest: `sha256:401630931a175661349a31510693720a9d6eea295ca1f663e4004bded15eadbf`. Report content SHA-256: `65071c7ba93d877d57757ad967b5dc6ec6f35d79306a2742ff7ff51a2a74ecbc`.

La corrección semántica se observa: gate_rate PA ahora es **0,774** en lugar del 1,000 incorrectamente informado por v1.0. Las demás métricas permanecen iguales porque solo se corrigió el flag de activación, no la decisión:
- Baseline: exactitud 0,857; cobertura 0,307; WAIT innecesario 0,079; latencia 1,00; gate_rate 0,500; unsafe 0.
- PA: exactitud 0,823; cobertura 0,214; WAIT innecesario 0,162; latencia 1,35; gate_rate 0,774; unsafe 0.
- Diferencia de exactitud PA−baseline: −0,034; IC aproximado 95% [−0,052895; −0,015105].

La versión 1.1 confirma que el arreglo de gate_rate no cambia la trayectoria decisional ni el resultado negativo/exploratorio de v1.0. Sigue sin haber evidencia humana ni de producción.


## 6. Reejecución sobre mainline — 26/12/2026

- PR: #331; HEAD evaluado: `5c38057e1029d79b3ea86044995c1c377e1e2d89`.
- GitHub Actions run: `51876083456`; job `synthetic-protocol`: success.
- Artifact: `libelula-omega11-synthetic-report`; artifact ID: `17884160685`.
- ZIP digest: `sha256:75d16616e1ac88d887e1d543f4c9d071e3d5eab2fc2e939cb48949ba1b2b4a45`.
- Report content SHA-256: `65071c7ba93d877d57757ad967b5dc6ec6f35d79306a2742ff7ff51a2a74ecbc`.

El resultado reproduce las métricas v1.1 históricas: baseline exactitud 0,857 y PA 0,823; diferencia −0,034 (IC aproximado 95% [−0,052895; −0,015105]). La conclusión permanece negativa/exploratoria para esta configuración: no promover estos umbrales como política general.
