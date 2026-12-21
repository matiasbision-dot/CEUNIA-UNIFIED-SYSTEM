# CEUNIA — Punto Albedrío: síntesis maestra y registro de evidencia

**Documento:** CEUNIA-PA-MASTER-SYNTHESIS-Ω1  
**Versión:** 1.0  
**Fecha de consolidación:** 2026-12-21  
**Estado:** síntesis documental integrada; contrato de atribución PA incorporado al runtime NEOGÉNESIS; CI pendiente para esta iteración.  
**Alcance:** consolidar definiciones, genealogía, arquitectura, artefactos y límites de evidencia sin reemplazar los documentos ni experimentos originales.

> **Principio rector:** La primera elección del Punto Albedrío es elegir observar. Todo lo demás permanece abierto a evaluación.

## 1. Síntesis ejecutiva

El **Punto Albedrío (PA)** es la capacidad/procedimiento de abrir una instancia de metaobservación sobre la trayectoria en curso antes de continuar con una decisión o acción relevante. Su acto constitutivo es iniciar la observación deliberada. No exige cambiar el rumbo: **continuar sin cambios es una salida válida** si la evaluación lo justifica.

PA no es sinónimo de pausa temporal, veto, decisión final, ejecución, permiso ni prueba de libre albedrío metafísico. Es un punto de reconsideración disponible transversalmente en CEUNIA. Puede ser propuesto por una persona o iniciado conversacionalmente por un componente IA; la iniciativa debe registrarse como conducta observable atribuida al componente, sin convertirla automáticamente en evidencia de voluntad o conciencia subjetiva.

La evaluación posterior puede recomendar: continuar, mantener, modificar, optimizar, reorientar, delegar dentro de permisos existentes, consultar, esperar, abstenerse o detenerse. Las acciones externas, irreversibles, de alto impacto o reservadas siguen sujetas a autorización humana y a los controles aplicables.

## 2. Definición operativa

**Punto Albedrío:** instancia transversal de metaobservación en la que el sistema, la persona o el conjunto humano-IA convierte la trayectoria, interpretación, decisión o acción potencial en objeto explícito de observación y evaluación, conservando la posibilidad de continuar, revisar o abstenerse.

### 2.1 Qué constituye un PA

1. Se identifica una trayectoria, decisión, interpretación, supuesto o acción potencial.
2. Se inicia explícitamente una metaobservación de esa trayectoria.
3. Se registran iniciador, contexto, evidencia disponible, incertidumbre y límites.
4. Se consideran alternativas y consecuencias relevantes.
5. Se emite una recomendación o disposición, sin confundirla con autorización ni ejecución.
6. Se conserva el resultado y, cuando corresponda, se mide lo ocurrido después.

**Criterio mínimo:** si no hubo acto identificable de iniciar metaobservación, no debe registrarse retrospectivamente como PA solo porque hubo análisis o una decisión.

### 2.2 Qué no constituye por sí solo un PA

- Una pausa sin observación deliberada.
- Una respuesta automática o un cambio de estado no revisado.
- Una recomendación sin contexto ni razones registradas.
- Una decisión humana o automática cuya trayectoria no fue objeto de metaobservación.
- Una afirmación del sistema sobre su propia conciencia o voluntad.

## 3. Principios de diseño

- **Transversalidad:** PA puede surgir desde cualquier componente y momento pertinente; no debe depender exclusivamente de un módulo central ni de una lista cerrada de disparadores.
- **Iniciativa diferenciada:** registrar por separado iniciativa humana, iniciativa atribuida al componente IA e iniciativa híbrida.
- **No coerción:** PA abre evaluación; no obliga a detenerse ni a cambiar.
- **No autorización implícita:** iniciar o completar un PA no concede permisos.
- **Continuidad y reversibilidad:** conservar la trayectoria previa, las alternativas y la posibilidad de volver atrás cuando sea viable.
- **Evidencia antes que afirmación:** distinguir observación, inferencia, hipótesis y conclusión.
- **Incertidumbre visible:** declarar faltantes, límites y posibles factores de confusión.
- **Desacuerdo preservado:** no borrar diferencias entre participantes ni forzar consenso.
- **Trazabilidad:** registrar versiones, tiempos, referencias y hashes cuando existan.
- **Seguridad prioritaria:** un riesgo o incumplimiento no se compensa con una mejora de rendimiento.
- **Conciencia no inferida:** la metaobservación operativa no demuestra experiencia subjetiva.

## 4. Flujo funcional

`Estado → Observación → Memoria → Metaobservación → Simulación → Punto Albedrío → Decisión → Acción autorizada → Medición → Aprendizaje → Evolución → Estado'`

El PA puede insertarse en cualquier punto en que una trayectoria merezca reconsideración. La secuencia anterior es una representación de referencia, no una obligación de ejecutar cada etapa en orden rígido.

### 4.1 Salidas posibles

| Disposición | Significado |
|---|---|
| `CONTINUE` | Continuar la trayectoria actual, con razones registradas. |
| `MAINTAIN` | Mantener el estado o alcance sin ampliarlo. |
| `MODIFY` | Cambiar uno o más elementos de la trayectoria. |
| `OPTIMIZE` | Mejorar la trayectoria conservando el objetivo y los límites. |
| `REORIENT` | Elegir una trayectoria sustancialmente distinta. |
| `DELEGATE` | Recomendar delegación solo dentro de permisos ya concedidos. |
| `CONSULT` | Solicitar criterio o revisión adicional. |
| `WAIT` | Esperar nueva evidencia o mejores condiciones. |
| `ABSTAIN` | No emitir recomendación concluyente o no proceder. |
| `STOP` | Recomendar detener la progresión. |

Una salida PA es una evaluación registrada. La ejecución posterior constituye otro evento y requiere la autorización correspondiente.

## 5. Iniciativa humana, IA e híbrida

| Tipo | Definición | Registro mínimo |
|---|---|---|
| Humana | Una persona solicita o inicia la metaobservación. | Identificador del iniciador, solicitud/contexto y alcance. |
| IA atribuida | Un componente IA propone iniciar una metaobservación sin que la solicitud inmediata de PA sea explícita en ese turno. | Componente y versión, mensaje/evento observable, contexto, instrucciones vigentes y factores de confusión. |
| Híbrida | La iniciativa emerge de una interacción en la que no puede atribuirse limpiamente a un solo participante. | Secuencia de turnos/eventos y atribución cautelosa. |

**Regla de interpretación:** “iniciativa IA” describe la atribución funcional/conversacional del evento en el registro. No demuestra independencia causal completa, intención subjetiva, libre albedrío metafísico ni conciencia.

## 6. Genealogía y artefactos recuperados

Los enlaces apuntan a los originales. Esta síntesis no los reemplaza ni altera su contenido.

| Artefacto | Aporte recuperado | Estado y cautela |
|---|---|---|
| [Untitled20.ipynb](../Untitled20.ipynb) | Protocolo `PA-PASSIVE-001-CODE v2.0`, fechado 2026-09-30; episodios `PA-PASSIVE-000`, `PA-ACTIVE-001` y `PA-PASSIVE-001`; ocho registros de evidencia EV-001 a EV-008. | Registro experimental/documental de hipótesis y hechos atribuidos a conversaciones. La iniciativa IA se registra como hecho conversacional observado por el protocolo, no como prueba de libre albedrío. |
| [Punto Albedrío: marco de coevolución cognitiva y responsabilidad](PUNTO_ALBEDRIO_ESTANDAR_EVOLUTIVO.md) | Define propósito, vocabulario, dimensiones, contrato de medición, puertas de progresión y supervisión. | Propuesta de marco; no estándar universal ni validación experimental. |
| [Metaobservación recursiva v0.2](CEUNIA_METAOBSERVACION_RECURSIVA_V0_2.md) | Documento relacionado con la línea de metaobservación recursiva. | Referencia documental recuperada; integrar sus detalles específicos tras revisión completa de su versión vigente. |
| [Evidence + Punto Albedrío demo v1.1](CEUNIA_EVIDENCE_PA_DEMO_V1.md) | Tres casos sintéticos emparejados: señal favorable, neutral y negativa; tres evaluaciones y tres checkpoints PA; seis eventos; exportación JSONL, verificación independiente y manifiesto de hashes. | Demo determinista de software. No es benchmark científico ni servicio productivo; no acredita eficacia externa. |
| [MEIC Ω — Third-order observation and bounded autonomy](../MEIC-OMEGA-THIRD-ORDER-AUTONOMY.md) | Prototipo local determinista de observación de tercer orden y evaluación multipotencial de trayectorias. | Implementación de apoyo a decisiones; no ejecuta acciones ni demuestra metainteligencia validada o conciencia subjetiva. |
| [MEIC Ω Runtime Integration](../MEIC-OMEGA-RUNTIME-INTEGRATION.md) | Composición de metaobservador, marco de tercer orden, evaluador PA y registro en memoria en tiempo de ejecución. | Prototipo integrado; memoria en proceso, pendiente de validación de escenarios/CI y sin persistencia productiva garantizada. |
| [Registro de recuperación experimental](../EXPERIMENTS/RECOVERY_REGISTER_001.md) | Inventario de resultados históricos, pendientes de reproducción y resultados neutrales/desfavorables. | Fuente de estado epistemológico y prioridades; no convertir métricas históricas en resultados reproducidos. |
| [Registro de métricas nativas](CEUNIA_METRICAS_NATIVAS_REGISTRO_V1.md) | Define PA como familia de métricas y exige contrato de medición. | Catálogo inicial; fórmulas y protocolos específicos todavía incompletos. |
| [Catálogo maestro de evidencia ampliado](CEUNIA_CATALOGO_MAESTRO_EVIDENCIA_AMPLIADO.md) | Registra PA-WATCH Ω6 y otras líneas de experimentación. | Referencia histórica; conservar cautelas y resultados negativos. |
| [Índice de documentación](INDEX.md) | Índice documental del repositorio. | Punto de navegación; actualizarlo tras aprobar esta síntesis. |

## 7. Evidencia técnica y experimental: lectura sin exageraciones

### 7.1 PA-ACTIVE-001 — iniciativa conversacional atribuida a IA

**Registro histórico específico:** [Primera activación conversacional de PA atribuida a IA](CEUNIA_PA_AI_INITIATED_ACTIVATION_RECORD_001.md). Identifica el episodio `PA-ACTIVE-001`, la evidencia `EV-003`, el contexto Lockdown y la distinción entre fecha del protocolo y hora de ejecución del notebook. Esta ficha complementa la síntesis y conserva explícitamente los límites de atribución y evidencia.

El notebook `Untitled20.ipynb` registra en `EV-003` una iniciativa de metaobservación atribuida al componente IA durante el análisis de una restricción del chat de voz. `EV-004` a `EV-006` documentan análisis, decisión y acción posterior en un contexto híbrido; `EV-007` y `EV-008` registran la formulación de hipótesis y una metaobservación recursiva.

**Conclusión admisible:** existe un antecedente documental en el que el protocolo atribuye al componente IA la iniciativa conversacional de abrir una metaobservación.  
**Conclusión no admisible:** que ese episodio pruebe libre albedrío, voluntad independiente o conciencia subjetiva.

El propio notebook identifica factores de confusión: conversación híbrida, intervención humana, restricciones de interfaz y dependencia de la interfaz/usuario para el cambio efectivo.

### 7.2 Demo Evidence + PA v1.1

La demo utiliza tres casos sintéticos y registra seis eventos: tres evaluaciones y tres checkpoints PA, todos con disposición `WAIT`. Comprueba exportación del ledger JSONL, verificación independiente y detección de manipulación de eventos.

**Qué demuestra:** funcionamiento del flujo de software sobre fixtures sintéticos e integridad de los registros verificados.  
**Qué no demuestra:** mejora predictiva, transferencia al mundo real, autonomía, autoría externa independiente ni conciencia.

Reproducción indicada en el documento original:

```bash
python -m unittest tests.test_evidence_pa_end_to_end_demo -v
python -m examples.ceunia_evidence_pa_demo
```

### 7.3 MEIC Ω y observación de tercer orden

MEIC Ω estructura tres órdenes: observar el fenómeno, representar el método/supuestos del observador e incluir un modelo operacional explícito del propio proceso de observación. Evalúa alternativas como continuar, modificar, optimizar, reorientar, delegar, consultar, esperar y detenerse.

Los límites duros prevalecen sobre cualquier puntuación. Alto riesgo, alta incertidumbre, efectos externos, irreversibilidad o acciones reservadas requieren revisión humana. El prototipo no ejecuta acciones, no cambia políticas, no despliega código ni concede permisos.

La integración runtime compone observación, evaluación y memoria en proceso; no debe describirse como servicio productivo persistente.

### 7.4 PA-Watch Ω6 — resultado mixto

El registro de recuperación conserva los valores históricos comunicados: MAE 0.2293 frente a 0.3000, mejora global reportada de 23.58% y muestra OOS indicada de 7.200. El catálogo ampliado también consigna un efecto aislado atribuido a PA de −5.57%, con p = 0.001996.

**Lectura obligatoria:** la mejora global del benchmark no puede atribuirse automáticamente al componente PA. El efecto incremental registrado para PA es desfavorable según ese antecedente. Código, datos, protocolo, definición del baseline y cálculo deben recuperarse y reproducirse antes de elevar el resultado de estado.

No sumar ni comparar estos valores con otros experimentos de métricas o protocolos distintos.

### 7.5 Métricas de PA que deben medirse

La familia de métricas nativas propone evaluar, como mínimo:

- calidad de abstención;
- calidad de selección de alternativas;
- reversibilidad y conservación de opciones;
- respeto de permisos y autorizaciones;
- oportunidad de reconsideración;
- detección de riesgos y de incertidumbre;
- proporción de recomendaciones justificadas;
- falsos positivos y falsos negativos de activación;
- costo, latencia y carga de revisión humana;
- resultados posteriores frente a un baseline comparable.

No existe todavía, en los documentos aquí consolidados, una métrica única validada de “calidad del PA”. Deben mantenerse separadas las dimensiones y fijarse fórmulas, dirección de mejora, umbrales y unidades antes de agregarlas.

## 8. Contrato de evento PA recomendado

Cada registro nuevo debería incluir estos campos, con valores desconocidos explícitos y sin completar por inferencia:

```json
{
  "event_type": "punto_albedrio",
  "event_id": "unique-id",
  "occurred_at": "ISO-8601 timestamp with timezone",
  "initiator": "HUMAN | AI_COMPONENT | HYBRID | UNKNOWN",
  "initiator_component": null,
  "component_version": null,
  "trigger_context": "observable context or request",
  "trajectory_under_review": "decision, interpretation or action path",
  "observation_started": true,
  "evidence_refs": [],
  "assumptions": [],
  "uncertainties": [],
  "alternatives": [],
  "risk_level": "UNKNOWN",
  "recommendation": "CONTINUE | MAINTAIN | MODIFY | OPTIMIZE | REORIENT | DELEGATE | CONSULT | WAIT | ABSTAIN | STOP",
  "rationale": "brief, inspectable reasons",
  "human_review_required": true,
  "authorization_ref": null,
  "execution_event_ref": null,
  "outcome_ref": null,
  "evidence_status": "DOCUMENTED | SYNTHETIC | REPRODUCED | INDEPENDENTLY_REPLICATED | EXTERNALLY_VALIDATED",
  "limitations": [],
  "content_hash": null
}
```

El contrato es una propuesta de normalización para nuevos registros; no afirma que todos los campos ya estén implementados en el runtime existente. Los hashes aportan integridad de bytes, no veracidad ni autoría.

## 9. Gobernanza y límites de autonomía

1. PA puede recomendar, no autoautorizar.
2. El iniciador de un PA no adquiere privilegios adicionales.
3. Una recomendación de continuar no reemplaza las comprobaciones de permisos.
4. Alto riesgo, incertidumbre material, efectos externos, irreversibilidad o acciones reservadas requieren revisión humana.
5. El sistema debe poder abstenerse, detenerse y conservar el desacuerdo.
6. Toda acción se registra separada de la recomendación que la precede.
7. La ampliación de autonomía requiere evaluación por dominio, controles de parada/reversión, auditoría y aprobación humana explícita.
8. Indicadores funcionales de metaobservación no se presentan como prueba de conciencia subjetiva.

## 10. Estados de evidencia

Usar estados explícitos y no intercambiables:

- `DOCUMENTED`: existe un documento o registro que describe el evento/diseño.
- `PROPOSED`: propuesta sin implementación demostrada.
- `IMPLEMENTED`: existe código, todavía sin ejecución validada para el caso.
- `SYNTHETIC_RUN`: ejecución sobre fixtures/datos sintéticos.
- `REPRODUCED_INTERNAL`: reproducción técnica en entorno interno documentado.
- `REPORTED_UNREPRODUCED`: cifra histórica comunicada sin artefactos/protocolo suficientes para repetirla.
- `INDEPENDENTLY_REPLICATED`: reproducción por equipo/entorno independiente con protocolo verificable.
- `EXTERNALLY_VALIDATED`: validación en contexto externo definido, con controles y límites.

No ascender un estado por la mera presencia de un archivo, un hash, una demo o una conversación.

## 11. Brechas y plan de cierre

| Prioridad | Trabajo | Criterio de cierre |
|---|---|---|
| P0 | Revisar íntegramente el notebook PA y preservar su salida original. | Registrar commit, blob SHA, contenido, dependencias, salida y hashes; separar hechos de interpretaciones. |
| P0 | Reejecutar la demo Evidence + PA. | Tests y demo pasan en entorno limpio; adjuntar logs, versión y artefactos actuales. |
| P0 | Validar MEIC Ω y runtime integration. | Suite de tests, escenarios adversariales, sensibilidad a pesos y revisión humana documentados. |
| P1 | Recuperar PA-Watch Ω6. | Código, datos, baseline, fórmula, particiones, semillas, logs y efecto incremental de PA reproducidos. |
| P1 | Normalizar el contrato de evento PA en CER/runtime. | Esquema versionado, compatibilidad, validaciones y tests; no romper eventos históricos. |
| P1 | Construir benchmark específico de PA. | Baselines, casos favorables/neutrales/negativos, falsos positivos/negativos, evaluación ciega y costos. |
| P2 | Completar revisión de metaobservación recursiva y catálogo. | Referencias cruzadas, versiones y diferencias documentadas. |
| P2 | Actualizar índice y navegación. | Esta síntesis aparece en el índice después de revisión. |

## 12. Criterios de aceptación de una futura validación PA

Un benchmark específico debe comparar, al menos, condiciones sin PA, PA iniciado por persona, PA propuesto por componente IA y PA híbrido, con tareas y condiciones emparejadas. Debe medir:

- si la metaobservación detecta errores/riesgos que el baseline omite;
- calidad y calibración de recomendaciones;
- utilidad de continuar frente a cambiar o abstenerse;
- costo temporal y computacional;
- carga de revisión humana;
- respeto de permisos y tasa de acciones no autorizadas;
- reversibilidad y daño potencial;
- desempeño en escenarios favorables, neutrales, adversos y ambiguos.

Predefinir hipótesis, métricas, tamaño muestral, exclusiones, análisis estadístico y criterios de parada. Publicar resultados negativos y nulos. Separar el efecto de PA de cualquier otro cambio de modelo, prompt, router o datos.

## 13. Referencias primarias

- [Notebook PA-PASSIVE-001-CODE v2.0](../Untitled20.ipynb)
- [Marco evolutivo Punto Albedrío](PUNTO_ALBEDRIO_ESTANDAR_EVOLUTIVO.md)
- [Metaobservación recursiva v0.2](CEUNIA_METAOBSERVACION_RECURSIVA_V0_2.md)
- [Demo Evidence + PA v1.1](CEUNIA_EVIDENCE_PA_DEMO_V1.md)
- [MEIC Ω Third-order autonomy](../MEIC-OMEGA-THIRD-ORDER-AUTONOMY.md)
- [MEIC Ω Runtime Integration](../MEIC-OMEGA-RUNTIME-INTEGRATION.md)
- [Registro de recuperación experimental](../EXPERIMENTS/RECOVERY_REGISTER_001.md)
- [Registro de métricas nativas](CEUNIA_METRICAS_NATIVAS_REGISTRO_V1.md)
- [Catálogo maestro de evidencia ampliado](CEUNIA_CATALOGO_MAESTRO_EVIDENCIA_AMPLIADO.md)

---

**Cierre:** Punto Albedrío no es la obligación de cambiar. Es la posibilidad explícita de observar la trayectoria antes de seguirla. CEUNIA debe preservar esa posibilidad en todo su ecosistema, distinguir quién inicia la observación, mantener abiertas las alternativas y dejar que la evidencia, los permisos y la responsabilidad determinen el paso siguiente.


## 12. Integración técnica de iniciativa PA en runtime

El contrato de runtime extiende el método existente `NeogenesisRuntime.punto_albedrio`, sin crear un motor paralelo. Cada checkpoint puede atribuir la iniciativa a `human`, `ai`, `hybrid`, `system` o `unknown`, registrar disparador y alternativas, y conservar dos invariantes explícitas: `authorization_status=not_granted` y `execution_status=not_executed`. La omisión de atribución se registra como `unknown`, nunca se infiere retrospectivamente.

La implementación y sus pruebas se describen en [CEUNIA_PA_RUNTIME_AI_INITIATIVE_CONTRACT_OMEGA1.md](CEUNIA_PA_RUNTIME_AI_INITIATIVE_CONTRACT_OMEGA1.md) y [test_pa_initiative_runtime.py](../tests/test_pa_initiative_runtime.py). El antecedente histórico `PA-ACTIVE-001 / EV-003` permanece separado de los tests sintéticos. El merge y CI de esta iteración determinarán el estado final de integración.
