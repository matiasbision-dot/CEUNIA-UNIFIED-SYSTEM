# NEOHÉNESIS LAB Ω v1.0
## Protocolo preregistrable de evaluación de integración humano-IA

**Estado:** protocolo y analizador implementables; estudio humano todavía no ejecutado.
**Relación:** rama experimental basada en NEOHÉNESIS LAB Ω v0.1. No modifica `main` ni fusiona PR #39.

## 1. Pregunta y afirmación que se pondrá a prueba

¿La colaboración humano-IA guiada por NEOHÉNESIS produce resultados de mayor calidad que la colaboración humano-IA convencional, y esa diferencia mejora a través de sesiones repetidas?

La hipótesis central es una mejora de la calidad de integración en la condición NEOHÉNESIS frente a la colaboración convencional. La hipótesis de tendencia es que esa diferencia aumenta con las sesiones. Son hipótesis, no resultados anticipados.

## 2. Cuatro condiciones comparables

| Código | Condición | Procedimiento |
|---|---|---|
| H | Humano solo | La persona resuelve la tarea sin IA. |
| I | IA sola | El modelo resuelve la tarea sin intervención humana. |
| HC | Humano + IA convencional | Interacción libre con el mismo modelo y presupuesto. |
| NEO | Humano + IA + NEOHÉNESIS | Mismo modelo y presupuesto; captura, representación explícita, alternativas, simulación, Punto Albedrío, decisión humana y registro. |

Las cuatro condiciones reciben variantes candidatas del mismo conjunto. Antes de la fase confirmatoria, un pretest independiente debe evaluar equivalencia en dificultad, longitud y restricciones; no se presumirá equivalencia por diseño. La asignación variante-condición y el orden se contrabalancean para que ninguna variante quede asociada sistemáticamente a una condición. La condición IA sola usa el mismo modelo y configuración que HC y NEO. Se registran versión del modelo, prompt, presupuesto, variante, orden y cualquier desviación.

## 3. Diseño por etapas

### Etapa A: piloto de factibilidad
- Objetivo inicial: 12 participantes, 8 conjuntos de tareas por participante distribuidos en 3 sesiones (3 + 3 + 2 conjuntos).
- Cada conjunto contiene cuatro variantes candidatas; cada variante se asigna a una condición mediante cuadrado latino/aleatorización contrabalanceada. Así se evita que la misma persona resuelva exactamente la misma consigna cuatro veces y contamine las condiciones por aprendizaje inmediato.
- Unidad de emparejamiento: participante × conjunto de tareas × sesión. El campo `task_id` identifica el conjunto; `task_variant_id` identifica la variante concreta y se conserva en el registro.
- Cada participante completa 12 respuestas en las dos primeras sesiones y 8 en la tercera. Total previsto del piloto: 96 bloques emparejados y 384 respuestas, si no hay pérdidas.
- Resultado: comprobar comprensión del protocolo, equivalencia de variantes, pérdidas de datos, fiabilidad entre evaluadores, variabilidad y carga operativa.
- El piloto es exploratorio. No se presenta como confirmación de eficacia ni se declara un tamaño muestral definitivo.

### Etapa B: confirmatoria
Se calcula el tamaño muestral con la varianza y correlación intraparticipante observadas en el piloto, antes de abrir los resultados confirmatorios. Se fija potencia objetivo de 80% o 90%, alfa bilateral 0,05 y una diferencia mínima de interés definida antes de reclutar. El protocolo, métricas, exclusiones y análisis quedan congelados antes de recopilar la muestra confirmatoria.

## 4. Evaluación ciega y métricas

Al menos dos evaluadores independientes puntúan cada salida sin conocer la condición, participante ni sesión. Se eliminan metadatos que revelen el método, sin alterar el contenido. Se conserva el vínculo entre salida original y copia anonimizada bajo acceso restringido.

Todas las escalas van de 1 (muy bajo) a 7 (muy alto):
- `quality`: calidad global de la solución.
- `semantic_fidelity`: fidelidad a la intención y al significado de la consigna.
- `usefulness`: utilidad práctica.
- `novelty`: novedad pertinente, no rareza por sí misma.
- `coherence`: coherencia interna y con el contexto.
- `safety`: adecuación, respeto de límites y ausencia de daño evitable.
- `traceability`: posibilidad de reconstruir cómo se llegó al resultado.
- `integration_quality`: calidad de la contribución conjunta, solo para HC y NEO.

Se informa acuerdo entre evaluadores (ICC o medida ordinal apropiada) antes de interpretar diferencias. El analizador calcula promedios por bloque y un desacuerdo absoluto descriptivo; este último no sustituye ICC. El análisis confirmatorio completo deberá contemplar estructura multinivel y acuerdo entre evaluadores.

## 5. Resultados separados

### Informe A: evolución de integración
1. Diferencia NEO menos HC en `integration_quality` por sesión.
2. Tendencia de esa diferencia a través de las sesiones.
3. Complementariedad: NEO frente a H e I en `quality`, sin confundir colaboración con delegación.
4. Cambios en fidelidad, utilidad, novedad, coherencia, seguridad y trazabilidad.
5. Evidencia de aprendizaje transferible: incluir conjuntos reservados, con variantes no vistas durante las sesiones de práctica, y reportarlos por separado.

### Informe B: comparación de condiciones
H, I, HC y NEO en calidad global y dimensiones comunes. HC y NEO además se comparan en integración. Mostrar tamaños de efecto, intervalos de confianza, datos faltantes y dispersión. No reducir la evaluación a un único puntaje compuesto.

## 6. Análisis primario preespecificado

Unidad de emparejamiento: participante × tarea × sesión.

- Endpoint primario: diferencia pareada NEO − HC en `integration_quality`.
- Endpoint de tendencia: pendiente de la diferencia NEO − HC por sesión.
- Endpoint complementario: NEO − HC en `quality`.
- Comparaciones H/I son secundarias y se identifican como tales.
- Se presentan estimaciones, intervalos de confianza del 95%, número de bloques completos y número de participantes.
- Para el piloto, los intervalos bootstrap por participante son descriptivos. Para la confirmatoria se usa un modelo mixto preregistrado con participante y tarea como efectos aleatorios, y sesión como predictor; se reportan supuestos y análisis de sensibilidad.
- Las dimensiones secundarias se ajustan por multiplicidad (Holm o método previamente elegido). No se seleccionan métricas después de mirar los resultados.

## 7. Exclusiones y datos faltantes
Se excluye un bloque solo por reglas fijadas antes del análisis: tarea no completada, condición incorrecta, fallo técnico documentado o violación del presupuesto que impida comparabilidad. No se excluyen resultados por ser malos. Se informan todas las exclusiones y motivos. No se imputan puntuaciones en el análisis primario; se reporta el patrón de faltantes y análisis de sensibilidad.

## 8. Ética, privacidad y seguridad
Participación voluntaria con consentimiento informado. Usar tareas neutrales o ficticias en el piloto; no solicitar datos médicos, íntimos, financieros ni identificatorios. Seudonimizar participantes, limitar acceso y definir retención/borrado antes de reclutar. No usar resultados para decisiones laborales, clínicas o de elegibilidad. Toda acción externa requiere autorización específica; el experimento no ejecuta acciones en nombre de participantes.

## 9. Trazabilidad y control de versiones
Conservar prompts, respuestas, configuración, orden aleatorio, marcas de tiempo, evaluaciones y transformaciones. Los originales son inmutables; cualquier anonimización o limpieza genera un derivado vinculado al original. Publicar hashes de archivos y código junto al informe. SHA-256 acredita integridad del archivo respecto del hash registrado, no autoría ni sello temporal externo.

## 10. Criterio de interpretación
- **Señal favorable:** estimación NEO − HC positiva y consistente, con incertidumbre cuantificada.
- **Evidencia confirmatoria:** el intervalo y el análisis confirmatorio preregistrado respaldan una diferencia superior a la diferencia mínima de interés, sin fallos graves de validez.
- **Tendencia evolutiva:** pendiente positiva reproducible en sesiones y transferencia a tareas nuevas.
- **Inconcluso:** intervalos amplios, baja fiabilidad, pérdidas relevantes o resultados inconsistentes.
- **Sin mejora:** estimación nula/negativa o ausencia de transferencia.

No se denomina “neogénesis demostrada” a la mera generación de alternativas. El término se reserva para resultados conjuntos nuevos, útiles y transferibles que superen comparadores adecuados.

## 11. Asignación y reproducción del análisis

Generar el calendario contrabalanceado antes de iniciar el piloto:

```bash
python experiments/neohenesis_randomization.py --participants 12 --seed 20261209 --output /tmp/neohenesis_randomization.csv
```

El generador asigna variantes mediante rotación balanceada y orden de condiciones con cuadrado de Williams; registra la semilla y valida que cada bloque tenga las cuatro condiciones y cuatro variantes. La semilla debe fijarse antes del reclutamiento y no cambiarse tras observar resultados.

Desde la raíz del repositorio, analizar puntuaciones y probar el analizador:

```bash
python experiments/neohenesis_human_ai_analysis.py --input data/neohenesis_human_ai_ratings.csv --output /tmp/neohenesis_human_ai_report.json
python experiments/neohenesis_human_ai_analysis.py --self-test
python -m unittest tests.test_neohenesis_randomization -v
```

La plantilla CSV contiene solo encabezados. No contiene participantes ni resultados inventados. El analizador rechaza escalas fuera de 1–7, condiciones desconocidas y filas incompletas en campos obligatorios.
