# CEUNIA Ω — Experimento de entropía silenciosa, anclaje y recuperación de coordinación

**Versión:** 0.1.0  
**Estado:** protocolo propuesto; no ejecutado.  
**Tipo:** experimento sintético local, sin proveedores externos ni datos personales.

## 1. Pregunta

¿Un mecanismo de anclaje verificable y memoria persistente reduce el costo de coordinación y los errores frente a un sistema que conserva una suposición compartida no verificada?

La hipótesis no es que el anclaje cree energía física ni que viole la segunda ley. Se mide si reduce recursos operativos desperdiciados en consultas redundantes, reconstrucción de contexto y retrabajo.

## 2. Diseño experimental

Simular dos o más agentes con estados privados complementarios. En cada episodio:

1. Generar un recurso/dato y asignarlo a una ubicación o agente.
2. Introducir una suposición compartida incorrecta o incompleta (por ejemplo, «el otro ya lo tiene»).
3. Ejecutar una tarea que requiere localizar y transmitir el dato.
4. Medir costo de coordinación y tasa de éxito.
5. En la condición experimental, permitir un anclaje que contenga afirmación, fuente, tiempo, alcance y hash.
6. Propagar el anclaje por el canal y conservarlo en un registro persistente.
7. Repetir tareas relacionadas para medir si se evita reconstruir la misma distinción.
8. Comparar contra condiciones de control equivalentes.

## 3. Condiciones

| Condición | Canal | Anclaje | Memoria |
|---|---|---|---|
| A: control base | Mensajes ad hoc | No | Volátil |
| B: canal simple | Canal explícito | No | Volátil |
| C: anclaje efímero | Canal explícito | Sí | Volátil |
| D: arquitectura completa | Canal explícito | Sí, verificable | Persistente |

Los presupuestos de mensajes, cómputo y tiempo deben ser comparables. El orden de condiciones se aleatoriza por semilla.

## 4. Métricas

- **Éxito de resolución:** proporción de episodios en que el dato correcto se localiza y utiliza.
- **Consultas redundantes:** número de mensajes que vuelven a solicitar una distinción ya disponible.
- **Retrabajo:** operaciones repetidas por pérdida o contradicción de contexto.
- **Latencia de coordinación:** tiempo simulado desde la necesidad hasta la disponibilidad del dato.
- **Costo operativo:** mensajes, tokens/cómputo simulado y pasos de agente.
- **Error de macroestado:** diferencia entre estado compartido y estado de referencia.
- **Entropía de Shannon:** incertidumbre sobre variables declaradas, con distribución estimada explícitamente.
- **Información mutua:** solo calcularla cuando haya variables conjuntas y muestras suficientes; no inferirla de etiquetas compartidas.
- **Tasa de anclajes incorrectos o vencidos:** mide el riesgo de que el mecanismo propague afirmaciones inválidas.
- **Costo de mantenimiento:** almacenamiento, validación y consultas del registro persistente.

No sumar estas magnitudes en una puntuación única sin normalización y justificación. Reportar resultados por separado e intervalos de incertidumbre.

## 5. Controles metodológicos

- Mismas semillas, episodios, dificultad y presupuestos entre condiciones.
- Registrar tanto éxitos como fallos, incluidos anclajes falsos, vencidos o contradictorios.
- Separar datos generados, observaciones, inferencias y valores de referencia.
- Evitar fuga de información: el agente no puede acceder al estado verdadero salvo por el canal previsto.
- Medir el costo de crear, verificar, consultar y mantener los anclajes.
- Incluir un control donde el anclaje sea incorrecto para comprobar si la Gate detecta conflictos.
- No asumir independencia estadística por separar episodios en el tiempo.
- Publicar código, configuración, semillas, resultados y hash del artefacto ejecutado.

## 6. Criterio de éxito provisional

La condición D debe mejorar de forma reproducible el éxito o reducir costos de coordinación frente a A y B, sin aumentar de manera inaceptable la propagación de información falsa, los anclajes vencidos o el costo de mantenimiento.

El umbral numérico se fijará antes de ejecutar el experimento, no después de observar los resultados. Si D no supera a C, la persistencia adicional no queda justificada. Si el anclaje incorrecto se propaga sin detección, la arquitectura falla su gate de seguridad aunque mejore la latencia.

## 7. Interpretación permitida

Un resultado favorable apoyaría una afirmación limitada: «el anclaje y la memoria reducen determinados costos de coordinación en este entorno sintético».

No demostraría por sí solo:
- una nueva ley termodinámica;
- conversión física de entropía en energía disponible;
- conciencia subjetiva artificial;
- superioridad general de CEUNIA;
- desempeño en entornos reales;
- causalidad universal fuera del diseño experimental.

## 8. Estado

**No ejecutado.** No hay métricas, resultados ni SHA de ejecución que reportar todavía.
