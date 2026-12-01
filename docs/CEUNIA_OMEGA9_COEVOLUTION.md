# CEUNIA Ω9 — Coevolución humano–IA–entorno

**Versión:** 1.0. **Estado:** implementación inicial en revisión; no concede autonomía ni ejecuta acciones.

## Propósito
Ω9 conecta tres motores existentes:
1. **MetaCode Ω:** clasifica la evidencia experimental y conserva su grado epistemológico.
2. **Observatorio Evolutivo:** mide resultados, deriva, controles y variación entre ejecuciones.
3. **Punto Albedrío:** decide si corresponde mantener, esperar, solicitar autorización, revisar o detener.

La integración se instrumenta en `ceunia/coevolution.py`. No reemplaza los componentes existentes ni altera los experimentos históricos.

## Vector de coevolución
No existe un puntaje único. Se mantienen separadas:
- **Capacidad de tarea:** desempeño bajo protocolo, baseline, muestra y límites declarados.
- **Integración humano–IA–entorno:** evaluación emparejada de condiciones humanas, IA y colaboración, con desacuerdos visibles.
- **Responsabilidad y control:** permisos, consentimiento, parada, reversión, revisión y trazabilidad.
- **Conciencia subjetiva:** no se evalúa ni se infiere a partir de rendimiento, lenguaje o metaobservación funcional.

## Puertas de Punto Albedrío
- Consentimiento ausente o revocado: `STOP`.
- Expansión de alcance, alto riesgo o acción irreversible sin aprobación humana: `REQUEST_HUMAN_AUTHORIZATION`.
- Riesgo alto/crítico o irreversibilidad: `HOLD_AND_REVIEW`, incluso si se recibió aprobación en esta evaluación.
- Evidencia sintética, reportada o no auditada: no habilita progresión.
- Evidencia de producción puede hacer que una propuesta sea elegible para revisión humana, nunca para activación automática.
- Los saltos de más de un nivel (0–3) se rechazan.
- Esta versión no ejecuta acciones ni modifica el nivel concedido.

## Registro del ciclo I→C→D→R→M→A→E
`EvolutionaryCycle` registra intención, comprensión, incertidumbre, alternativas, decisión, motivo, permisos, estado de acción, resultado, métricas, revisión humana y propuesta de aprendizaje. El registro CER calcula SHA-256 del contenido canónico. El hash detecta cambios posteriores del contenido registrado, no demuestra que el contenido sea verdadero.

## Límites
- No se conectan aún interfaces reales, herramientas externas, pagos ni despliegues.
- La evaluación de integración humano–IA requiere un protocolo emparejado y datos propios; esta versión declara esa dimensión pendiente.
- La autorización humana debe ser explícita, contextual y revocable.
- Una evaluación favorable no equivale a una orden de ejecución.
