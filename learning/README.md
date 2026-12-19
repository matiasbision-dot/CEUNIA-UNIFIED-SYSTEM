# CEUNIA — Clúster Interno de Aprendizaje Evolutivo

**Versión:** 1.0.0  
**Estado:** política arquitectónica incorporada; almacenamiento restringido y automatización de ciclo aún pendientes.

## Propósito

Conservar resultados negativos, errores, desviaciones, hipótesis descartadas y resultados inconclusos como insumos de aprendizaje continuo, sin convertirlos en material de exposición pública ni en etiquetas permanentes de una persona, agente o módulo.

**Principio:** conservar para aprender; transformar para evolucionar; comunicar con criterio.

## Dos planos diferenciados

### 1. Evolución observable y comunicación externa

Presenta capacidades, avances y resultados que cuentan con evidencia suficiente para el nivel de madurez que se declara. No debe presentar prototipos como productos operativos, ni pruebas de software como validación científica.

La comunicación externa puede compartir aprendizajes agregados o transformaciones verificadas cuando resulte útil, sin divulgar expedientes internos, datos sensibles, trazas privadas o detalles innecesarios de errores.

### 2. Clúster interno de aprendizaje evolutivo

Conserva, con acceso restringido y trazabilidad:
- resultados negativos, nulos, contradictorios e inconclusos;
- errores técnicos, fallos de proceso y desviaciones;
- hipótesis descartadas y condiciones de no reproducibilidad;
- causa raíz, contexto, versión, evidencia y responsables de revisión;
- correcciones propuestas, ensayos posteriores y aprendizajes extraídos.

No es una vitrina pública ni un cementerio de fallos. Es un entorno de trabajo vivo.

## Ciclo de transformación

1. **Captura:** registrar el evento sin borrar ni reescribir el original.
2. **Clasificación:** distinguir error, resultado negativo, nulo, contradicción, incertidumbre o limitación de medición.
3. **Análisis:** identificar contexto, alcance, causa probable y grado de confianza.
4. **Transformación:** formular una corrección, nueva hipótesis, restricción o mejora.
5. **Reevaluación:** diseñar una prueba reproducible y comparar con la línea base.
6. **Aprendizaje:** registrar qué cambió, qué no cambió y qué permanece desconocido.
7. **Promoción:** trasladar a evolución observable solo la capacidad o conclusión que haya superado los criterios definidos.

Estados sugeridos: `CAPTURED`, `UNDER_ANALYSIS`, `TRANSFORMATION_PROPOSED`, `RETEST_PENDING`, `RETESTED`, `LEARNING_CLOSED`. El cierre significa que el ciclo documentado terminó, no que la hipótesis sea universalmente verdadera.

## Contrato mínimo de cada registro

- ID y fecha/hora con zona horaria.
- Módulo, versión, entorno y contexto.
- Tipo de hallazgo y estado epistemológico.
- Referencias al artefacto original y su hash.
- Descripción interna y alcance del hallazgo.
- Análisis de causa y nivel de confianza.
- Transformación propuesta y responsable de revisión.
- Protocolo de reevaluación, resultado y versión posterior.
- Decisión de promoción, conservación o nueva iteración.

Los originales son append-only: las correcciones generan nuevas versiones enlazadas; no borran el antecedente.

## Acceso y protección

- Acceso por necesidad funcional, roles y permisos explícitos.
- Separación de credenciales, datos personales y expedientes de aprendizaje.
- Minimización, seudonimización y retención definida cuando corresponda.
- Registro de lectura, modificación, exportación y revisión.
- No copiar registros internos a canales públicos, demos o documentación abierta.
- La carpeta `learning/` de este repositorio contiene únicamente esta política y su esquema público. No debe alojar casos internos ni trazas privadas mientras el repositorio y sus permisos no estén verificados como entorno restringido.

## Regla de comunicación responsable

No se exponen públicamente los expedientes de errores como exhibición. Se comunica el progreso positivo que esté respaldado y el nivel real de evidencia.

Esto no autoriza a ocultar contradicciones materiales ni a presentar una conclusión engañosa. Cuando se publique una afirmación técnica o científica, deben declararse metodología, alcance, limitaciones y evidencia relevante de forma honesta, preferentemente agregada o anonimizada cuando los detalles internos no sean necesarios.

## Límite de madurez

Esta política define el comportamiento esperado. No demuestra que exista ya almacenamiento privado, control de acceso, cifrado, auditoría de accesos ni automatización del ciclo. Esas capacidades requieren implementación y pruebas separadas.


## Resultados negativos y ablationes sintéticas

Estos registros se conservan para aprendizaje y no se elevan a claims públicos ni a validación de capacidades reales:
- [Ω20 SINGULAR-01: benchmark Meta-Admin proxy](experiments/CEUNIA_OMEGA20_SINGULAR01_BENCHMARK.md)
- [Ω20.1: ablation de agregación y Punto Albedrío](experiments/CEUNIA_OMEGA20_1_PA_ABLATION.md)

La carpeta `learning/` es una clasificación lógica, no una barrera de permisos. La privacidad efectiva depende de la visibilidad del repositorio. No incluir información personal, conversaciones privadas, credenciales ni datos de clientes.
