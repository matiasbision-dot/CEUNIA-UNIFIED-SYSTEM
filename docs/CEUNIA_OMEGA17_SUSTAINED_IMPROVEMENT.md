# CEUNIA Ω17: automatización por mejora estadísticamente sostenida

## Propósito

Evaluar si un candidato mejora de forma sostenida frente al estándar vigente y si la recurrencia de esa mejora justifica proponer una automatización para autorización separada.

## Dos órdenes probabilísticos

**Primer orden:** dentro de cada ventana, se estima la probabilidad posterior de que una observación pareada favorezca al candidato frente al estándar. Se usa una prior Beta(1,1), con comparación de victorias y derrotas; los empates quedan fuera del denominador. El criterio predeterminado es P(mejora) >= 0.95.

**Segundo orden:** cada ventana que supera el criterio de primer orden cuenta como una ventana calificante. Una segunda distribución Beta(1,1) estima la probabilidad de que una ventana futura también califique. El criterio predeterminado es P(persistencia) >= 0.95.

## Regla de evaluación

La propuesta solo queda elegible cuando se cumplen simultáneamente:
- al menos 4 ventanas de evaluación;
- al menos 20 pares por ventana;
- mejora media no negativa en cada ventana calificante;
- 3 ventanas calificantes consecutivas;
- probabilidad de segundo orden >= 0.95;
- todos los criterios de gobernanza vigentes suministrados explícitamente como verdaderos.

Los valores predeterminados son umbrales iniciales de ingeniería, no calibración empírica universal. Deben versionarse y ajustarse por dominio, coste de error y riesgo.

## Actualización en tiempo real

El evaluador es sin estado: cada nueva evaluación incorpora las ventanas disponibles y recalcula ambas capas. Un servicio externo puede invocarlo al llegar nuevos resultados, pero este módulo no implementa un daemon, streaming, scheduler ni conexión de producción.

## Salvaguardas y limitaciones

- El estándar debe identificarse explícitamente y mantenerse comparable durante cada evaluación.
- La comparación es pareada y depende de que el diseño de ventanas y muestras sea válido.
- La segunda capa supone ventanas suficientemente independientes. Ventanas solapadas o contextos correlacionados inflan la evidencia; el caller debe evitarlo o modelar la dependencia.
- El módulo no corrige multiplicidad, drift, selección de métricas, sesgo de publicación ni confusión causal.
- Los criterios vigentes son entradas explícitas; no se infieren ni se relajan automáticamente.
- Resultado elegible significa candidato para autorización separada, no permiso de ejecución.
- Nunca ejecuta acciones ni cambia modelo, política, permisos o autonomía.

## Estados

- `HOLD_NO_AUTOMATION`: evidencia insuficiente, persistencia no demostrada o criterio vigente incumplido.
- `AUTOMATION_CANDIDATE_REQUIRES_SEPARATE_AUTHORIZATION`: evidencia estadística y criterios suministrados superados; requiere autorización externa explícita.

## Pruebas

Pruebas unitarias cubren mejora sostenida, una única ventana positiva, bloqueo por criterio de gobernanza, dirección de métrica, muestra insuficiente, IDs duplicados y validación de criterios. La existencia de tests no demuestra ejecución de CI.

## Autoría

CEUNIA — Néstor Matías de la Peña. Ω17 es un evaluador estadístico determinista de solo lectura.


## Contrato de orden y supuestos
Las ventanas se consumen en el orden entregado por el caller; para interpretar la racha de ventanas consecutivas deben suministrarse en orden cronológico. La segunda capa supone ventanas suficientemente independientes. Ventanas solapadas o contextos correlacionados pueden inflar la evidencia. El evaluador no corrige multiplicidad, selección de métricas, drift, sesgo de publicación ni confusión causal. La salida es un candidato para autorización separada, nunca ejecución.
