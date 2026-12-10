# CEUNIA · PROTOCOLO DEL ATRACTOR ÁUREO EVOLUTIVO Ω v1.0

**Estado:** hipótesis de diseño preregistrable. No es un resultado ni una afirmación de optimalidad universal.  
**Ámbito:** investigación aislada; no modifica decisiones productivas.  
**Principio:** explorar si una relación proporcional inspirada en la razón áurea ayuda a equilibrar calidad y sostenibilidad del aprendizaje, frente a alternativas simples y competitivas.

## 1. Definición matemática y límite epistemológico

La razón áurea es:

\[
\varphi = \frac{1+\sqrt{5}}{2} \approx 1.6180339887
\]

y su inversa:

\[
\varphi^{-1} \approx 0.6180339887
\]

Estas identidades matemáticas son conocidas. Que esa proporción mejore el aprendizaje, la adaptación o la evolución de un sistema es una **hipótesis experimental**, no una consecuencia matemática ni un hecho universal demostrado.

En este protocolo, el Atractor Áureo no representa una perfección final ni obliga a que las métricas adopten el valor 1.618. Es una política candidata de ponderación entre objetivos normalizados.

## 2. Pregunta de investigación

¿Una política que asigna aproximadamente 0.618 de peso a calidad y 0.382 a sostenibilidad produce mejores resultados de equilibrio que:
- priorizar solo calidad;
- ponderar calidad y sostenibilidad por igual;
- invertir la ponderación áurea;
- seleccionar soluciones mediante frontera de Pareto sin reducirlas a un único puntaje?

## 3. Variables operacionales

Cada tarea debe declarar antes del experimento:

- **Calidad (Q):** métrica primaria específica de la tarea, transformada a utilidad normalizada [0,1].
- **Sostenibilidad (S):** utilidad normalizada [0,1] que resume eficiencia y robustez mediante una regla fija y publicada antes de evaluar.
- **Guardrails:** seguridad, fidelidad y límites de costo. No se compensan con una Q o S alta; cualquier incumplimiento crítico invalida la opción.

Las funciones de normalización, los límites y el sentido de mejora deben fijarse por familia de tareas antes de observar los resultados de prueba. No se permite normalizar usando mínimos y máximos del conjunto de prueba.

## 4. Brazos comparativos

| Brazo | Política |
|---|---|
| A · Calidad | Maximizar Q, sujeto a guardrails |
| B · Equilibrio neutral | 0.50 Q + 0.50 S |
| C · Áureo | 0.618 Q + 0.382 S |
| D · Áureo inverso | 0.382 Q + 0.618 S |
| E · Pareto | Elegir dentro de la frontera no dominada con regla de desempate preregistrada |

Todos los brazos usan los mismos datos, presupuesto, candidatos, semillas y restricciones. Las ponderaciones se congelan antes de abrir el conjunto de prueba. No se ajustan después de ver resultados.

## 5. Hipótesis falsables

- H1: el brazo C mejora el equilibrio Q/S frente a A y B en tareas de prueba reservadas.
- H2: el brazo C no degrada Q más allá del margen práctico predefinido frente a A.
- H3: el brazo C no degrada robustez, eficiencia, seguridad ni fidelidad más allá de sus márgenes de no inferioridad.
- H4: cualquier ventaja de C se replica en semillas y familias de tareas independientes.
- H5: el brazo E puede igualar o superar C; si lo hace, la reducción a una proporción fija no aporta valor demostrado.

La hipótesis se considera no confirmada si los intervalos de incertidumbre incluyen ausencia de mejora, si se incumplen guardrails o si el efecto no se transfiere.

## 6. Métrica primaria y análisis

No se debe declarar ganador solo por un promedio compuesto. Informar por brazo:
- Q y S por separado;
- frontera de Pareto y dominancia;
- costo y velocidad de aprendizaje;
- retención y transferencia;
- calibración e incertidumbre;
- violaciones de guardrails;
- diferencias emparejadas por semilla y familia;
- intervalos de confianza y corrección por comparaciones múltiples.

El puntaje compuesto, si se presenta, es secundario y debe acompañarse siempre de sus componentes. Definir antes del estudio el margen de mejora práctica y los márgenes de no inferioridad.

## 7. Diseño y trazabilidad

1. Congelar tareas, semillas de desarrollo, validación y prueba/transferencia.
2. Definir normalizaciones y guardrails por familia antes de evaluar.
3. Comparar los cinco brazos bajo idénticos presupuestos.
4. Registrar decisiones, candidatos elegibles, puntajes, descartes y razones.
5. Mantener prueba y transferencia ocultas al proceso de selección.
6. Repetir en semillas y familias independientes.
7. Conservar resultados positivos, neutros y negativos.
8. Publicar código, configuración, hash de datos sintéticos y reporte reproducible.

Punto Albedrío revisa la evidencia y recomienda continuar, modificar, esperar o revertir. No debe favorecer el brazo áureo por su nombre o atractivo conceptual.

## 8. Criterios de decisión

- **Mejora validada:** ventaja práctica replicada, sin deterioro de guardrails y con transferencia.
- **Inconcluso:** intervalos amplios, resultados inestables o potencia insuficiente.
- **Sin valor añadido:** neutralidad frente a equilibrio 0.50/0.50 o Pareto.
- **Perjudicial:** peor calidad/transferencia o incumplimiento de guardrails.
- **Dependiente del dominio:** mejora solo en ciertas familias; limitar explícitamente su uso a esas familias.

## 9. Integración con CEUNIA

El Atractor Áureo se conecta conceptualmente con el Metaaprendizaje Evolutivo y Punto Albedrío:

**Atractor Áureo (política candidata) → comparación de estrategias → Metaobservación → Punto Albedrío → prueba independiente → aprendizaje documentado.**

El sistema no persigue una perfección inmóvil. Busca una armonía medible entre calidad, eficiencia, robustez y capacidad de adaptación, y conserva el derecho de la evidencia a demostrar que otra proporción o ninguna proporción fija funciona mejor.

## 10. Declaración central

**El Atractor Áureo es una hipótesis de armonización evolutiva: una referencia para explorar el equilibrio entre las partes y el todo, nunca una regla incuestionable. CEUNIA la pone a prueba, aprende de sus resultados y evoluciona también cuando la evidencia la contradice.**
