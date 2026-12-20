# CEUNIA Coherence · Meta-coherencia · Co-herencia
## Contrato de integración v1.0

**Estado:** contrato y kernel estructural de referencia.  
**Rama:** `integration/coherence-metacoherence-coherence-v1`  
**Alcance:** integración técnica inicial, no certificación ni validación comercial.

## 1. Tres dimensiones, tres responsabilidades

**Coherence (coherencia del objeto):** examina si un proceso, argumento o conjunto documental mantiene relaciones explícitas y trazables entre criterios, afirmaciones, fuentes, dependencias y contradicciones. La unidad de análisis es el objeto evaluado.

**Meta-coherencia (coherencia del método):** examina si el propio análisis es consistente: método y versión declarados, criterios definidos, cobertura, responsable evaluador, fecha, procedencia y reglas aplicadas. Revisa el instrumento que produce el diagnóstico, no solo el objeto diagnosticado.

**Co-herencia (coherencia relacional):** examina cómo se articulan perspectivas humanas y artificiales. Conserva autoría, posición, evidencia y desacuerdos. La convergencia no exige unanimidad; una diferencia fundamentada permanece visible para la deliberación.

**Co-razón** integra razones, contexto, evidencia y consecuencias. No es una puntuación ni un sustituto de la decisión.

## 2. Arquitectura integrada

CEUNIA Coherence es la capacidad/servicio que entrega un diagnóstico estructurado. Se apoya en tres capas:
1. `coherence_kernel`: inspección estructural de criterios, afirmaciones, evidencias y relaciones.
2. `meta-coherence`: inspección de la calidad y trazabilidad del método de evaluación.
3. `co-herencia`: representación de perspectivas y desacuerdos sin consenso forzado.

Flujo: `Intención y alcance → Inventario de fuentes → Criterios versionados → Afirmaciones y evidencias → Relaciones → Evaluación de las tres capas → Punto Albedrío → Informe y CER`.

## 3. Contrato de entrada

El kernel recibe `assessment_id`, `scope`, `created_at`, `method_id`, `method_version`, `reviewer_id`, y listas:
- `criteria[]`: `criterion_id`, `description`, `required`;
- `claims[]`: `claim_id`, `criterion_id`, `claim_type`, `text`, `evidence_refs[]`;
- `relations[]`: `from_claim`, `to_claim`, `relation_type` (`supports`, `contradicts`, `depends_on`);
- `perspectives[]`: `actor_id`, `position`.

Las referencias de evidencia apuntan a fuentes conservadas por el sistema llamador. El kernel no verifica el contenido de los documentos ni la autenticidad de una fuente externa.

## 4. Salida y tratamiento

La salida separa estado estructural, hallazgos por dimensión, cobertura de criterios, pares contradictorios, método/versión/revisor y estado de perspectivas: `NOT_ASSESSED`, `SINGLE_PERSPECTIVE`, `MULTI_PERSPECTIVE_ALIGNED`, `DIVERGENT_PERSPECTIVES`.

No existe un score compuesto de coherencia. Una contradicción no se resuelve por votación ni por prioridad arbitraria. La alineación de perspectivas no prueba que una afirmación sea verdadera. `STRUCTURALLY_COHERENT` solo significa que no se dispararon las reglas implementadas.

## 5. Integración con CEUNIA

- **Punto Albedrío:** presenta hallazgos, incertidumbres y alternativas; no concede permisos.
- **CER:** registra entrada, versión del método, referencias, hallazgos, revisión humana y resultado.
- **Memoria Viva / Living Graph:** conserva relaciones versionadas y procedencia, sin promover hipótesis a hechos.
- **INTER-IA:** recibe perspectivas de distintos agentes con identidad y procedencia explícitas.
- **ONECLICK UIOE:** puede invocar el análisis como capacidad de diagnóstico, pero no ejecuta acciones externas ni modifica datos del cliente.
- **CEUNIA Studio:** futura interfaz de revisión; el prototipo local actual no se convierte por este PR en servicio remoto.

## 6. Límites y salvaguardas

El kernel es determinista y estructural; no interpreta semántica natural ni verifica verdad factual. No sustituye auditoría profesional, legal, contable, de seguridad o certificación. No carga datos de clientes en demo pública. No contacta prospectos, transfiere datos, factura ni ejecuta cambios. Recomendaciones y acciones externas requieren revisión y autorización humana específicas. Se preservan resultados negativos, inconclusos y desacuerdos.

## 7. Pruebas y criterios de aceptación

La CI cubre las tres dimensiones, criterios no cubiertos, afirmaciones sin referencias, contradicciones, relaciones inválidas, identificadores duplicados y preservación de perspectivas divergentes. No hay score compuesto ni decisión automática.

El PR se considera integrable cuando pasan las pruebas del kernel, la oferta canónica queda indexada y no se introducen datos reales ni acciones externas. La demo Studio y el piloto comercial mantienen sus propias puertas de aceptación.

## 8. Relación con la oferta CEUNIA Coherence

La oferta canónica define alcance comercial, entregables, exclusiones, privacidad, cotización y aceptación del piloto. Este contrato técnico define el método y sus límites. Ambos documentos se complementan; ninguno implica demanda, clientes, ingresos ni validación externa.
