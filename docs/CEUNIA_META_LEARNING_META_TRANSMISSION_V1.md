# CEUNIA Meta-Learning & Meta-Transmission v1.0

**Estado:** implementación inicial en rama de propuesta.  
**Propósito:** convertir el ciclo «aprender, aprender a aprender, enseñar, aprender a enseñar y enseñar a enseñar» en un proceso registrable, evaluable y revisable.

## 1. Principio rector

CEUNIA no debe limitarse a acumular respuestas correctas. Debe desarrollar y evaluar la capacidad de:

1. aprender desde experiencia y evidencia;
2. reconocer qué método produjo el aprendizaje y bajo qué condiciones;
3. enseñar el conocimiento y el método;
4. comprobar comprensión, retención y transferencia;
5. comprobar si el receptor puede enseñar a un tercero;
6. preservar trazabilidad, límites y continuidad del linaje.

**Formulación:** aprender, aprender a aprender, enseñar, aprender a enseñar y enseñar a enseñar; transmitir la capacidad de evolucionar preservando la coherencia del linaje.

## 2. Ciclo operativo

`OBSERVAR → APRENDER → METAAPRENDER → ENSEÑAR → EVALUAR → ENSEÑAR A ENSEÑAR → TRANSMITIR → REVISAR`

Cada vuelta produce evidencia nueva. Una vuelta no se considera exitosa solo porque el receptor repita una respuesta: se evalúan por separado comprensión inmediata, retención, transferencia a un caso nuevo y capacidad de explicación/enseñanza.

## 3. Nueve controles constitutivos

Los ocho pilares no son pesos intercambiables ni una puntuación compensatoria:

- Vida
- Conciencia
- Libertad
- Amor
- Sabiduría
- Belleza
- Armonía
- Alegría

**Coherencia** preserva identidad y continuidad del linaje. Los nueve controles funcionan como gates: si alguno no pasa, la recomendación queda en `PA_HOLD`; no se compensa un fallo con una puntuación alta en otro pilar.

El gate implementado es explícito y declarativo. No afirma que una máquina pueda determinar objetivamente el cumplimiento moral de esos principios: requiere evaluación humana y justificación documentada. Los valores de los gates deben ser booleanos reales.

## 4. Métricas separadas

| Dimensión | Qué observa | Evidencia mínima |
|---|---|---|
| Ganancia de aprendizaje | Diferencia entre evaluación posterior y previa | Pre/post comparable |
| Retención | Conocimiento conservado tras un intervalo | Evaluación diferida |
| Transferencia | Aplicación en un problema nuevo | Tarea no usada en la enseñanza |
| Teach-back | Capacidad de explicar o enseñar el concepto | Rúbrica observada |
| Metaaprendizaje | Cambio de eficacia del método según contexto | Comparación replicable entre métodos |

No se calcula una media global que oculte una dimensión débil. Si faltan datos de retención, transferencia o teach-back, la salida es `PA_HOLD_INSUFFICIENT_EVIDENCE`. Si todas las dimensiones tienen evidencia y superan sus umbrales separados, el sistema propone `CANDIDATE_FOR_HUMAN_REVIEW`, nunca una aprobación automática.

**Umbrales iniciales de ingeniería:**
- Ganancia de aprendizaje mínima: delta post-pre ≥ 0.10.
- Retención, transferencia y teach-back: puntuación media ≥ 0.70.

Son parámetros separados porque la ganancia es una diferencia y las otras tres son puntuaciones absolutas. Ninguno es un estándar científico universal. Deben calibrarse por dominio, dificultad y diseño de evaluación. El reporte registra ambos umbrales para hacer visible la configuración utilizada.

## 5. Punto Albedrío y límites de autonomía

- El motor registra y describe evidencia.
- Puede recomendar revisar un método o llevar una propuesta a revisión humana.
- No cambia políticas por sí mismo.
- No ejecuta acciones externas, publica, cobra, contacta personas ni concede permisos.
- Una falla en el gate de principios detiene el registro de esa propuesta y devuelve `PA_HOLD`.
- La persona autorizada conserva la decisión final sobre cambios de política y efectos externos.

## 6. Contrato de datos y privacidad

- `learner_ref` debe ser seudónimo y de corta duración; nunca incluir nombre, correo, teléfono ni identificadores sensibles.
- `evidence_refs` debe apuntar a evidencia mínima y verificable, sin copiar datos personales innecesarios.
- El motor no transmite datos ni persiste automáticamente fuera del proceso.
- `export()` entrega un objeto compatible con JSON; el consumidor decide si lo guarda, dónde y por cuánto tiempo.
- Los timestamps automáticos son hora del proceso, no sellos de tiempo independientes ni prueba de autoría.

## 7. Uso mínimo

```python
from ceunia_meta_learning import (
    LearningEpisode, TeachingAttempt, MetaLearningEngine
)

engine = MetaLearningEngine()

engine.record_learning(LearningEpisode(
    objective="Resolver una clase de problemas",
    method="Ejemplos guiados y práctica",
    evidence_refs=["experiment:run-001"],
    context="dominio acotado",
    outcome_before=0.40,
    outcome_after=0.68,
    limitations=["muestra sintética"],
))

engine.record_teaching(TeachingAttempt(
    lesson_id="lesson-001",
    learner_ref="anon-learner-01",
    pre_assessment=0.25,
    post_assessment=0.78,
    retention_assessment=0.72,
    transfer_assessment=0.70,
    teach_back_assessment=0.73,
    evidence_refs=["rubric:lesson-001"],
))

report = engine.report()
print(report["decision"])
print(report["teaching_dimensions"])
```

## 8. Validación y evolución

Pruebas incluidas en `tests/test_meta_learning_engine.py`:

- registro de mejora de aprendizaje;
- gate de principios que detiene el registro;
- rechazo de valores no booleanos en los gates;
- métricas de enseñanza separadas y umbrales diferenciados;
- pausa por evidencia incompleta;
- límites de puntuación y umbrales;
- timestamp con zona horaria.

Comando local:

```bash
python -m unittest discover -s tests -p 'test_meta_learning_engine.py' -v
```

### Próximas pruebas requeridas

1. Comparar dos métodos de enseñanza con asignación y dificultad equivalentes.
2. Medir retención diferida y transferencia con tareas nuevas.
3. Medir si el receptor puede enseñar a un segundo receptor sin ayuda del sistema original.
4. Separar resultados por dominio, dificultad y modalidad.
5. Reportar tamaño de muestra, intervalos de confianza, datos faltantes y fallos.
6. Repetir en datos reales autorizados antes de cualquier afirmación de eficacia productiva.

## 9. Qué demuestra y qué no demuestra

Esta versión implementa un **registro y evaluador descriptivo** para el ciclo de metaaprendizaje y metatransmisión. Las pruebas unitarias verifican el comportamiento del código; no demuestran que CEUNIA haya aprendido en producción, que una persona haya adquirido una capacidad duradera, ni que exista conciencia subjetiva artificial.

La evolución se acepta por evidencia reproducible, transferencia efectiva, revisión humana y coherencia con los principios constitutivos.
