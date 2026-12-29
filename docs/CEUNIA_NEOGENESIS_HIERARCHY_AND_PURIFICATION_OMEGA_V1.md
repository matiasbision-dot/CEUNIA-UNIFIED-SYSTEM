# CEUNIA Ω — Jerarquía Neogenética y Purificación Evolutiva v1.0

**Autoría conceptual:** Néstor Matías de la Peña  
**Asistencia técnica:** IA  
**Estado:** especificación e implementación local del filtro de admisión; pendiente de CI del HEAD y revisión.

## 1. Decisión arquitectónica

**Neogénesis está por encima de MCP y de los demás protocolos externos en la jerarquía de CEUNIA.** No porque sustituya sus funciones técnicas, sino porque define el marco que observa, compara, aprende, evalúa y decide qué valor evolutivo puede tener lo que esas herramientas aportan.

MCP, A2A, APIs, SDKs, frameworks, modelos y conectores son medios de acceso, intercambio, cálculo o ejecución. No son autoridad epistemológica ni criterio evolutivo. Ningún proveedor, protocolo o herramienta puede declarar por sí mismo que una capacidad es una mejora de CEUNIA.

La jerarquía queda:

1. **Neogénesis / Meta-Neogénesis Ω³:** marco superior de generación, contraste y evolución del conocimiento y de los propios criterios de aprendizaje.
2. **Metaobservación y gobierno evolutivo:** examinan contexto, procedencia, evidencia, incertidumbre, impacto, riesgos y coherencia.
3. **Memoria Viva / CER / runtime:** conservan genealogía, resultados, versiones, decisiones y trazabilidad.
4. **Capacidades internas CEUNIA:** motores, especialistas, evaluación, planificación, interoperabilidad y seguridad.
5. **Protocolos y herramientas externas:** MCP, A2A, Function Calling, OpenAPI, SDKs, APIs y proveedores.
6. **Ejecución externa:** únicamente mediante autorización específica, aprobación humana cuando corresponda, límites, registro y posibilidad de revocación.

Es una jerarquía de autoridad y admisión, no una secuencia rígida de llamadas. Neogénesis puede consultar herramientas durante una investigación, pero estas no gobiernan sus criterios ni se promueven a sí mismas.

## 2. Regla de purificación

Purificar no significa borrar ideas, código o historia. Significa retirarles autoridad evolutiva cuando no alcanzan evidencia suficiente, conservando su procedencia y el motivo de su clasificación.

Toda afirmación o propuesta se separa en dos ejes que no deben confundirse:

- **Madurez técnica:** descubierta, documentada, especificada, implementada localmente, probada localmente, conectada en staging, verificada, desplegada y operativa.
- **Admisibilidad evolutiva:** afirmación, experimental, observada, reproducible, lista para revisión, adoptada, en cuarentena, rechazada o deprecada.

Una implementación puede estar probada y aun así no demostrar una mejora evolutiva. Una idea puede ser valiosa como hipótesis sin ser una capacidad validada. No se colapsan ambos ejes en un score único.

## 3. Estados de admisión evolutiva

| Estado | Criterio | Autoridad |
|---|---|---|
| ASSERTION | Declaración sin evidencia admisible | No admite promoción |
| EXPERIMENTAL_ONLY | Simulación o prueba sintética | Investigación, no validación real |
| HOLD | Falta evidencia, baseline, métrica, reproducibilidad, costo o análisis de riesgo | Espera y conserva brechas |
| OBSERVED | Resultado observado con fuente trazable | Evidencia descriptiva |
| REPRODUCIBLE | Resultado repetido bajo condiciones registradas | Puede avanzar a revisión |
| READY_FOR_REVIEW | Paquete completo de evidencia y limitaciones | Revisión humana independiente |
| ADOPTED | Decisión explícita, versionada y justificada | Puede incorporarse a conocimiento aprobado |
| QUARANTINED | Procedencia, seguridad o integridad dudosa | Aislado; no influye en decisiones |
| REJECTED | Refutado, perjudicial o no pertinente | Conservado como aprendizaje negativo |
| DEPRECATED | Fue válido para un contexto, pero ya no conviene | Se conserva genealogía y reemplazo |

El filtro implementado actualmente resuelve HOLD, EXPERIMENTAL_ONLY, QUARANTINED y READY_FOR_REVIEW. Los otros estados requieren eventos y decisiones explícitas; no se simulan como ya implementados.

## 4. Gate mínimo de mejora concreta

Una propuesta solo puede llegar a READY_FOR_REVIEW si declara:

- Identificador, alcance y beneficio pretendido.
- Evidencias identificables y recuperables.
- Baseline comparable anterior al cambio.
- Métrica de éxito predefinida y variación medida.
- Reproducibilidad demostrada.
- Costo, latencia, mantenimiento y recursos.
- Riesgos, seguridad, privacidad y efectos secundarios revisados.
- Limitaciones, contexto de validez y condiciones donde puede fallar.

Un resultado simulado permanece EXPERIMENTAL_ONLY. Una afirmación sin evidencia queda QUARANTINED. La falta de datos deja la propuesta en HOLD. Ningún estado autoriza ejecución ni adopción automática.

## 5. Purificación del ecosistema

La auditoría debe clasificar cada artefacto sin borrado destructivo:

- **Conservar:** evidencia, código y capacidades con utilidad demostrable.
- **Consolidar:** implementaciones duplicadas que puedan converger sin perder contratos ni procedencia.
- **Reparar:** capacidades útiles con pruebas, documentación o controles incompletos.
- **Experimentar:** hipótesis y prototipos con valor potencial, aislados de rutas productivas.
- **Poner en cuarentena:** afirmaciones sin procedencia, código sin dueño/contrato, integraciones no verificadas o resultados no reproducibles.
- **Deprecar:** redundancias o componentes superados, después de comprobar dependencias y conservar migración.
- **Rechazar:** propuestas refutadas o incompatibles con los principios constitutivos.

No se borra un artefacto por no estar validado. Se le retira el estatus de mejora confirmada y se preserva como histórico, experimental o pendiente.

## 6. Bucle de Neogénesis

Herramientas y fuentes → observaciones con procedencia → contraste con baseline → evaluación multidimensional → Punto Albedrío → revisión y autorización → adopción versionada → medición longitudinal → metaobservación de los criterios → nueva iteración.

Neogénesis observa tanto los resultados como el propio proceso de admisión: falsos positivos, falsos negativos, sesgos, costos de revisión, evidencia insuficiente y criterios obsoletos.

## 7. Métricas separadas

No hay una nota global que esconda fallas. Cada mejora debe reportar por separado:

- Eficacia: efecto en el resultado pretendido.
- Calidad: exactitud, robustez y consistencia.
- Reproducibilidad: estabilidad bajo repetición.
- Generalización: desempeño fuera de la muestra original.
- Costo total: cómputo, APIs, mantenimiento y complejidad.
- Latencia y disponibilidad.
- Seguridad, privacidad y reversibilidad.
- Coherencia con principios CEUNIA.
- Incertidumbre y limitaciones.
- Impacto neto frente al baseline.

## 8. Implementación local

- Motor de admisión: `ceunia/evolutionary_admission.py`.
- Pruebas: `tests/test_evolutionary_admission.py`.
- Este documento fija la jerarquía y el protocolo de purificación.

El motor es un filtro determinista inicial. No rastrea automáticamente todo el repositorio, no autentica revisores y no actualiza por sí solo el catálogo de conocimiento aprobado. Esas funciones requieren integración posterior y evidencia propia.

## 9. Criterio de éxito

CEUNIA mejora cuando una modificación produce una ventaja concreta, reproducible y neta frente a una línea base, sin degradar seguridad, privacidad, autonomía, coherencia o costo total. Más código, más conectores, más agentes y más conceptos no son mejoras por sí mismos.
