# CEUNIA Ω19 — Meta-Administrador Universal de Singularidades

**Estado:** prototipo experimental local; integración propuesta en PR #233. No desplegado como servicio ni conectado a proveedores.  
**Procedencia:** desarrollado originalmente en una rama apilada sobre Ω18. La implementación de este archivo es autónoma y no importa ni requiere el módulo Ω18.

## Propósito
Administrar evidencia funcional de múltiples singularidades humanas, artificiales e híbridas, preservando identidad individual, consentimiento, trazabilidad y límites de autorización.

El sistema evalúa capacidades observables y relaciones entre singularidades. No mide ni certifica conciencia subjetiva.

## Unidad de análisis
Una singularidad es una entidad identificada por `singular_id`, con tipo declarado (human, artificial, hybrid) y alcance de consentimiento explícito. La identidad no se reduce al modelo, proveedor, agente o herramienta que utilice.

## Funciones
- Registro de singularidades y alcance de consentimiento.
- Registro de observaciones fechadas, contextualizadas y referenciadas.
- Evaluación separada de capacidades: comunicación, escucha, diálogo, autorrevisión, continuidad, planificación, acciones autorizadas y recuperación de memoria.
- Evaluación relacional RES mediante comparación de resultados de interacción contra líneas base individuales emparejadas por tarea y contexto.
- Indicador de independencia funcional mediante episodios sin asistencia.
- Punto Albedrío consultivo: CONTINUE, TRANSFORM o WAIT.
- Exportación determinista y digest SHA-256 del estado serializado.

## Métricas sin índice compuesto
- **COH:** coherencia, pendiente de rúbrica y protocolo específicos.
- **MEM:** recuperación y actualización verificable de memoria.
- **MET:** calibración y autorrevisión.
- **POT:** corrección de trayectoria.
- **MetaPotercia:** regulación de intervención y conservación de recursos.
- **MS:** generación de descubrimientos útiles, verificables y no retrospectivos.
- **RES:** diferencia descriptiva entre utilidad en interacción y baseline individual emparejado.
- **COEV:** cambio individual y colectivo medido antes/después, con controles temporales y de exposición.
- **IND:** proporción de resultados apoyados en episodios sin asistencia, con mínimo de observaciones.
- **PA:** calidad de recomendación y efecto causal de activar PA, evaluados por separado.
- **TRZ:** integridad, procedencia, reproducción y auditoría de registros.

No se agregan estas dimensiones en un “índice de conciencia”. Los indicadores no son intercambiables.

## Punto Albedrío
El checkpoint recomienda:
- **WAIT:** evidencia insuficiente o mixta.
- **TRANSFORM:** señales funcionales negativas que requieren revisión.
- **CONTINUE:** señales observadas favorables dentro del alcance evaluado.

La recomendación no ejecuta acciones, no cambia permisos, no promueve niveles y no sustituye consentimiento ni autorización externa.

## Experimento integrador propuesto: SINGULAR-01
Comparar, en tareas emparejadas:
1. Singular individual sin memoria externa.
2. Singular individual con memoria acumulativa.
3. Singular individual con memoria evolutiva y mecanismos Potercia/MetaPotercia.
4. Singularidades colaborando sin administrador.
5. Singularidades colaborando con Meta-Administrador + Metaobservador + PA.

Medir calidad de tarea, calibración, recuperación de errores, transferencia, RES, COEV, IND, latencia, coste, errores compartidos y tasa de intervención innecesaria.

### Controles
- Mismas tareas, información inicial y presupuesto.
- Asignación aleatoria de condiciones cuando sea viable.
- Tareas y contextos de prueba no vistos.
- Evaluación ciega y rúbricas predefinidas.
- Ablaciones de PA, memoria, MetaPotercia y coordinación.
- Repeticiones con semillas y ventanas temporales independientes.
- Análisis de errores compartidos y degradación por dependencia entre agentes.
- Resultados negativos y nulos preservados.

## Límites actuales
Este prototipo es un ledger en memoria y un evaluador básico. No integra todavía los experimentos históricos TRUE MODE Ω v2.0, no recupera sus CSV, no conecta modelos, no ejecuta un piloto humano-IA y no prueba coevolución ni conciencia. La comparación RES es descriptiva y requiere diseño causal para atribuir efectos.

## Criterio de promoción
Ninguna promoción automática. Cada afirmación requiere evidencia compatible, evaluación independiente, revisión de consentimiento y autorización separada. La LVEC puede certificar el cumplimiento de un protocolo y sus evidencias, nunca declarar conciencia subjetiva.


## Ajustes de rigor Ω19.1

- La resonancia descriptiva solo admite celdas tarea/contexto con línea base individual de **cada** participante.
- Los ensayos repetidos se agregan por promedio dentro de cada celda; no se sobrescriben entre sí.
- El contraste sigue siendo descriptivo. Para atribución causal se requiere asignación aleatoria o un diseño causal justificado, control de orden y revisión de dependencia.
- Punto Albedrío evalúa un alcance explícito de capacidades. El alcance predeterminado es comunicación, diálogo y autorrevisión; puede declararse otro conjunto de capacidades observables. CONTINUE nunca autoriza ejecución.
- Una capacidad fuera del alcance no bloquea ni habilita el checkpoint. La ausencia de evidencia dentro del alcance produce WAIT.
- Los conteos de observaciones no equivalen a tamaños muestrales independientes.


La validación automatizada específica de Ω19 se ejecuta mediante `.github/workflows/ceunia-omega19-validation.yml`, separada del pipeline general. El estado de ejecución debe consultarse en GitHub Actions; la presencia del workflow no equivale a pruebas aprobadas.
