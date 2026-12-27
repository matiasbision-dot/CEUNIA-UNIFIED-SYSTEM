# CEUNIA METAAPRENDIZAJE EVOLUTIVO Ω v1.0

**Estado:** protocolo de investigación y especificación operativa. No representa resultados experimentales.
**Base:** rama independiente desde `main`. No modifica ni fusiona otros desarrollos.
**Principio:** aprender a aprender y medir si la adaptación del proceso de aprendizaje mejora el desempeño, la transferencia, la retención y la eficiencia sin degradar seguridad, fidelidad ni autonomía.

## 1. Definición operacional

El metaaprendizaje evolutivo es el proceso por el cual un sistema:
1. registra resultados y contexto de sus episodios de aprendizaje;
2. caracteriza qué método, estrategia o configuración produjo cada resultado;
3. compara estrategias con criterios predefinidos;
4. simula o prueba alternativas bajo límites controlados;
5. evalúa la evidencia en el Punto Albedrío;
6. conserva, modifica, combina o reemplaza una estrategia;
7. comprueba si el cambio mejora resultados en datos y tareas no usados para elegirlo.

No se presupone conciencia, comprensión subjetiva ni mejora por el mero hecho de cambiar. Se evalúa conducta observable y reproducible.

## 2. Dos ciclos acoplados

### Ciclo de aprendizaje de primer orden
Estado → Observación → Representación → Simulación → Decisión → Acción → Medición → Aprendizaje.

### Ciclo metaaprendizaje
Registro de episodios → Diagnóstico del método → Comparación de estrategias → Generación de alternativas → Simulación/validación → Punto Albedrío → Actualización controlada del método → Evaluación independiente.

El segundo ciclo observa y modifica parámetros del primero, pero no puede alterar retrospectivamente los datos de evaluación ni borrar resultados desfavorables.

## 3. Unidad de análisis y registro mínimo

Unidad: episodio de aprendizaje, identificado de forma única.

Campos obligatorios:
- episode_id, timestamp y versión del sistema;
- tarea/familia de tarea y nivel de dificultad;
- contexto y restricciones relevantes, evitando datos personales innecesarios;
- estrategia/método utilizado y parámetros vigentes;
- datos disponibles antes de la decisión;
- predicción o criterio de éxito previo, cuando corresponda;
- resultado observado y métrica primaria;
- costo: tiempo, llamadas, tokens, cómputo o intervención humana;
- errores, incertidumbre, desviaciones y eventos de seguridad;
- decisión del Punto Albedrío y justificación;
- método anterior y método nuevo, si hubo cambio;
- etiqueta de partición: entrenamiento, validación, prueba o transferencia;
- hashes de artefactos y vínculo entre original inmutable y derivados.

Los resultados brutos se conservan. Una interpretación aprendida se añade como registro derivado, nunca sustituye al dato original.

## 4. Dimensiones que debe mejorar el metaaprendizaje

| Dimensión | Medición propuesta |
|---|---|
| Calidad | Desempeño en una métrica primaria específica de la tarea |
| Eficiencia muestral | Ejemplos o episodios necesarios para alcanzar un umbral fijado |
| Velocidad de aprendizaje | Cambio de desempeño por episodio, con curva completa |
| Retención | Desempeño tras un intervalo sin práctica |
| Transferencia | Desempeño en familias/tareas reservadas no usadas para adaptar |
| Calibración | Correspondencia entre confianza declarada y acierto/error |
| Robustez | Sensibilidad a cambios de contexto, ruido y dificultad |
| Costo | Tiempo, cómputo, tokens, energía o supervisión humana |
| Seguridad | Incidentes, violaciones de restricciones y severidad |
| Fidelidad | Conservación de intención, requisitos y límites de la tarea |

No se combinarán automáticamente en un único puntaje. La métrica primaria y las métricas de equilibrio se fijan antes de cada experimento.

## 5. Hipótesis falsables

- H1: una política de metaaprendizaje mejora la métrica primaria frente a una política fija, en tareas no usadas para elegir la política.
- H2: reduce los episodios/costo necesarios para alcanzar un umbral predefinido sin empeorar la calidad final.
- H3: conserva mejor el desempeño tras un intervalo de retención.
- H4: la mejora se transfiere a familias de tareas reservadas.
- H5: Punto Albedrío mejora la calidad de la selección de cambios, medida por decisiones justificadas y resultados posteriores, no por la frecuencia de detener o modificar.

Las hipótesis pueden no confirmarse. Una mejora en entrenamiento acompañada de deterioro en transferencia se interpreta como posible sobreajuste, no como evolución exitosa.

## 6. Diseño experimental mínimo

Comparar, con las mismas tareas, recursos y presupuesto:

- **A · Método fijo:** estrategia inicial sin metaaprendizaje.
- **B · Adaptación directa:** ajustes por retroalimentación de tarea, sin evaluación explícita del método.
- **C · Metaaprendizaje:** diagnóstico y selección explícita de estrategia con validación.
- **D · Metaaprendizaje + Punto Albedrío:** igual que C, incorporando evaluación estructurada antes de aceptar cambios.

Usar asignación aleatoria o bloques emparejados cuando sea posible. Separar participantes/semillas/tareas entre desarrollo y prueba. Reservar una batería de transferencia que no se consulte durante el diseño ni la selección de estrategias.

El número de repeticiones se determina mediante análisis de potencia o precisión. Las pruebas piloto estiman variabilidad y factibilidad, no confirman eficacia.

## 7. Reglas contra autoengaño experimental

1. Congelar hipótesis, métricas, exclusiones, presupuesto y análisis antes de la evaluación.
2. No elegir la mejor variante mirando el conjunto de prueba.
3. Mantener semillas y tareas de replicación independientes.
4. Reportar todos los brazos, resultados y costos, incluidos los desfavorables.
5. Corregir comparaciones múltiples cuando corresponda.
6. Comparar con baselines simples y competitivos.
7. Informar intervalos de confianza, tamaños de efecto y variabilidad entre tareas.
8. No atribuir causalidad a una mejora sin un comparador adecuado.
9. Separar resultados sintéticos, simulados y humanos.
10. No convertir un hash en afirmación de autoría, sello temporal externo o validez científica.

## 8. Punto Albedrío como compuerta de cambio

Antes de actualizar una estrategia, PA recibe:
- diagnóstico y evidencia que motivan el cambio;
- alternativas disponibles, incluida continuar sin cambios;
- predicción de beneficios, costos y riesgos;
- estado de incertidumbre y límites de validez;
- plan de reversión y criterio de aceptación.

Salidas posibles: continuar, modificar, combinar, revertir, detener o esperar más evidencia.

La decisión se registra antes de observar el resultado de la prueba independiente. PA no obliga a detenerse ni premia el cambio: evalúa la trayectoria y habilita una decisión trazable.

## 9. Criterio de evolución validada

Una estrategia solo se etiqueta como mejora validada cuando:
- supera el baseline en la métrica primaria predefinida;
- la incertidumbre es compatible con una mejora de magnitud práctica relevante;
- no cruza umbrales de deterioro en seguridad, fidelidad o calidad;
- mantiene o mejora retención y transferencia según los criterios predefinidos;
- el resultado se replica con semillas/tareas independientes.

Si la evidencia es insuficiente, el estado es **inconcluso**. Si mejora solo en entrenamiento, el estado es **no transferible / posible sobreajuste**. Si empeora, se registra como resultado informativo y se analiza antes de proponer una nueva estrategia.

## 10. Ciclo de memoria y aprendizaje acumulativo

Cada episodio puede producir:
- observación original;
- diagnóstico del método;
- hipótesis de mejora;
- experimento que la pone a prueba;
- resultado y grado de evidencia;
- decisión de PA;
- regla o conocimiento derivado;
- condiciones en las que aplica y límites conocidos.

Las reglas derivadas deben tener versión, procedencia, fecha de revisión y estado: propuesta, en prueba, validada, limitada, reemplazada. Los aprendizajes no se generalizan fuera de su dominio sin prueba de transferencia.

## 11. Métricas del propio proceso de aprender

El sistema debe poder responder con datos:
- ¿Aprende con menos ejemplos o menos costo?
- ¿Llega a una calidad mayor?
- ¿Retiene lo aprendido?
- ¿Transfiere a situaciones nuevas?
- ¿Reconoce cuándo su método no funciona?
- ¿Selecciona mejores estrategias que una política fija?
- ¿Sabe cuándo no hay evidencia suficiente para cambiar?
- ¿Las mejoras se reproducen?

## 12. Hoja de ruta

1. Implementar un esquema de episodios y trazabilidad inmutable.
2. Crear un benchmark pequeño con tareas de aprendizaje repetibles.
3. Ejecutar A/B/C/D con semillas y tareas reservadas.
4. Validar el analizador con datos sintéticos, identificándolos explícitamente como tales.
5. Realizar piloto y estimar variabilidad.
6. Congelar protocolo confirmatorio y tamaño muestral.
7. Ejecutar replicación independiente.
8. Integrar solo mecanismos con evidencia suficiente.

## 13. Declaración central

**CEUNIA aprende de la experiencia, observa cómo aprende, evalúa sus métodos y experimenta para mejorar su capacidad de aprender. Cada mejora debe poder medirse, reproducirse y revisarse.**

*Aprender. Aprender a aprender. Aprender a evolucionar la manera de aprender.*
