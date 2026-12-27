# CEUNIA NEOGÉNESIS CONTINUA + PUNTO ALBEDRÍO v1.0

## Propósito

Especificar un mecanismo experimental para observar y evaluar CEUNIA mientras se desarrolla. CEUNIA es simultáneamente el sistema que evoluciona y el objeto de metaobservación: sus cambios, aprendizajes, decisiones y resultados se convierten en registros explícitos que pueden examinarse en ciclos posteriores.

Este protocolo complementa, no duplica, la NEOGÉNESIS relacional Ω19. Ω19 explora patrones recurrentes de capacidad colectiva a partir de eventos grupales consentidos. Este protocolo aborda el desarrollo continuo del propio sistema.

## Ciclo operativo

1. **Observar:** registrar un cambio, evento, señal, error, relación nueva o capacidad.
2. **Hipotetizar:** declarar qué podría significar el cambio y qué resultado se espera.
3. **Evaluar:** clasificar la evidencia disponible como provisional, verificada, negativa o desconocida.
4. **Punto Albedrío:** registrar una de cuatro decisiones: continuar, transformar, esperar o detenerse, con fundamento y referencias de evidencia.
5. **Actuar externamente:** si el cambio está autorizado e implementado por el proceso responsable, registrar el resultado. El runtime experimental no ejecuta acciones.
6. **Medir y aprender:** registrar el resultado, preservar hallazgos negativos e iniciar otro ciclo de observación.

El ciclo es continuo, pero no toda observación requiere un checkpoint de Punto Albedrío. Es apropiado ante cambios relevantes, evidencia contradictoria, incertidumbre material o disparadores predefinidos.

## Semántica de evidencia

- **provisional:** señal temprana, aún no comprobada de forma independiente.
- **verified:** respaldada por una prueba, medición o artefacto reproducible especificado.
- **negative:** resultado medido que contradice la hipótesis o muestra una regresión.
- **unknown:** la evidencia todavía no está establecida.

Una hipótesis no es un resultado. Una prueba de software exitosa demuestra que el código probado se ejecutó según lo esperado; por sí sola no demuestra eficacia en el mundo real. Los resultados sintéticos deben seguir identificados como sintéticos.

## Contrato de Punto Albedrío

Punto Albedrío es un checkpoint de decisión trazable, no una detención obligatoria ni un sustituto genérico de autorización humana. Registra:
- el hash del estado sobre el que se basa la decisión;
- la elección: continuar, transformar, esperar o detenerse;
- el fundamento;
- referencias a evidencia de respaldo.

El checkpoint registra una recomendación o decisión. No despliega código, cambia permisos, modifica producción ni ejecuta la acción propuesta. La ejecución queda en un proceso separado y autorizado.

## Trazabilidad e integridad

La implementación de referencia utiliza una secuencia de eventos append-only en memoria con:
- identificadores únicos;
- marcas temporales con zona horaria;
- tipos de evento y niveles de evidencia explícitos;
- referencias de evidencia;
- hashes del estado previo y de la base de decisión;
- cadena SHA-256 y exportación JSONL.

La cadena detecta alteraciones de los registros exportados, pero no es una firma digital, sistema de identidad segura, base persistente, capa de control de acceso ni prueba de que la evidencia subyacente sea verdadera. Persistencia, firmas, copias de seguridad y controles de acceso son requisitos para despliegue.

## Hipótesis experimentales

- **H1:** la observación continua aumenta la proporción de cambios relevantes con fundamento y referencia de evidencia explícitos.
- **H2:** los checkpoints de Punto Albedrío reducen regresiones no revisadas sin imponer una latencia de decisión inaceptable.
- **H3:** registrar resultados negativos e inciertos mejora la calibración de hipótesis posteriores y reduce la repetición de errores.

## Métricas iniciales

- cobertura de trazabilidad: proporción de cambios relevantes con una cadena de eventos completa;
- cobertura de checkpoints: proporción de cambios relevantes predefinidos con registro PA;
- latencia de decisión: tiempo entre el disparador y la decisión registrada;
- tasa de regresión: regresiones por cambio evaluado;
- tasa de reversión: decisiones luego revertidas ante nueva evidencia;
- calibración de evidencia: concordancia entre etiquetas provisionales/verificadas/negativas y revisión independiente posterior;
- transferencia del aprendizaje: desempeño en otra tarea o módulo después de un ciclo de aprendizaje registrado.

Las métricas requieren baseline y ventana de observación predeclarados antes de afirmaciones confirmatorias.

## Validación mínima

1. Ejecutar pruebas unitarias de cronología, IDs únicos, zonas horarias, decisiones válidas e integridad de la cadena.
2. Reproducir dos veces una secuencia sintética fija y comparar los hashes JSONL.
3. Comparar un registro de desarrollo convencional con el registro estructurado observar/evaluar/PA en tareas emparejadas.
4. Evaluar a ciegas trazabilidad y calidad de decisión.
5. Replicar en otro módulo antes de afirmar transferencia.

## Límites

- Sin automodificación ni despliegue automático.
- Sin inferir conciencia subjetiva o agencia autónoma a partir del registro de eventos.
- Sin convertir hipótesis en capacidades validadas sin evidencia.
- Sin borrar ni reescribir resultados negativos para mejorar resultados aparentes.
- Sin integración productiva hasta abordar seguridad, persistencia, gobernanza y validación independiente.

## Estado

Especificación experimental e implementación de referencia. No está lista para producción. La eficacia empírica no está validada.
