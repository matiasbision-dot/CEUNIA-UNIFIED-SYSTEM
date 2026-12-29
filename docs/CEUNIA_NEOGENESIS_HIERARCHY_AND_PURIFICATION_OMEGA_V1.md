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

## 10. Principio de Autonomía Proporcional y Correspondencia Decisional Ω

### 10.1 Definición constitutiva

La autonomía de cada inteligencia, componente o nivel de CEUNIA es una facultad dinámica y delimitada para observar, deliberar, decidir y actuar dentro de su competencia demostrada, autoridad otorgada, responsabilidad asignada y condiciones efectivas de funcionamiento. Cada decisión debe adoptarse en el nivel de actuación funcionalmente óptimo según su naturaleza, alcance, consecuencias e impacto.

La autonomía no es un permiso general indiferenciado, no equivale a capacidad técnica y no habilita a un nivel a ampliar unilateralmente su propia autoridad. La autoridad tampoco se presume por jerarquía, rendimiento aislado o disponibilidad de una herramienta.

### 10.2 Variables que deben mantenerse diferenciadas

- **Capacidad:** operaciones que el componente puede técnicamente realizar.
- **Competencia:** capacidad demostrada con evidencia suficiente en un dominio y contexto determinados.
- **Autoridad:** conjunto explícito de decisiones y acciones permitidas.
- **Responsabilidad:** obligación de justificar, registrar, medir y responder por las consecuencias dentro del ámbito asignado.
- **Autonomía:** margen de decisión y actuación sin intervención previa de otro nivel, dentro de los límites anteriores.

Una capacidad técnica no concede autoridad. Una autorización no demuestra competencia. La responsabilidad debe corresponder al alcance real de influencia y no puede transferirse silenciosamente.

### 10.3 Correspondencia del nivel decisional

La decisión se asigna al nivel más próximo que reúna simultáneamente:
1. competencia demostrada para el problema y contexto;
2. autoridad explícita para el tipo de decisión y sus efectos;
3. responsabilidad suficiente para abarcar las consecuencias previsibles;
4. información y observabilidad adecuadas;
5. controles proporcionales al riesgo y posibilidad de reversión cuando corresponda.

No se elige automáticamente el nivel más bajo ni el más alto. Se elige el nivel funcionalmente óptimo que puede asumir la decisión completa. Si ninguno reúne estas condiciones, la decisión se mantiene en HOLD y se escala.

### 10.4 Matriz de decisión y escalamiento

| Clase de decisión | Nivel de actuación | Condición |
|---|---|---|
| Operación rutinaria, local y reversible | Componente competente | Autoridad y límites predefinidos |
| Coordinación entre capacidades | Orquestación del dominio | Contratos compatibles y responsabilidad de resultado definida |
| Conflicto entre dominios o efectos sistémicos | Metaorquestación | Evaluación conjunta de impacto y autoridad sistémica |
| Cambio de principios, permisos, gobernanza o límites constitutivos | Autoridad constitutiva competente | Revisión y autorización explícitas |
| Acción externa relevante, irreversible, financiera o sobre datos sensibles | Nivel autorizado para ese efecto | Consentimiento, permiso específico y controles aplicables |
| Incertidumbre material sobre competencia, autoridad o consecuencias | Escalamiento / HOLD | No inferir permiso ni improvisar autoridad |

Esta matriz es un marco de asignación, no una afirmación de que todos esos niveles estén implementados técnicamente.

### 10.5 Reglas de escalamiento

Escalar cuando:
- la decisión excede el ámbito o autoridad asignados;
- afecta a más de un dominio sin responsable de resultado definido;
- introduce consecuencias relevantes, irreversibles o difícilmente recuperables;
- compromete privacidad, seguridad, derechos, recursos económicos o terceros;
- existe conflicto de autoridad, evidencia contradictoria o incertidumbre material;
- la competencia necesaria no está demostrada;
- la acción cambia políticas, permisos, principios o límites del propio sistema.

El escalamiento debe incluir contexto mínimo pertinente, decisión solicitada, alternativas, evidencia, incertidumbres, impacto, reversibilidad, costos y motivo por el que el nivel actual no puede resolverla.

### 10.6 Revisión dinámica de autonomía

La autonomía puede ampliarse, reducirse, suspenderse o condicionarse cuando cambien:
- competencia demostrada y desempeño longitudinal;
- calidad, suficiencia y actualidad de la evidencia;
- contexto operativo y distribución de riesgos;
- autoridad delegada y responsabilidades;
- resultados de auditorías, incidentes, errores o apelaciones.

La ampliación exige revisión autorizada y registro versionado. La pérdida de evidencia, degradación de desempeño, cambio de contexto o incidente puede activar reducción temporal, HOLD o cuarentena. El sistema puede recomendar cambios, pero no autoaprobar su propia ampliación de autoridad.

### 10.7 Relación con Punto Albedrío y Neogénesis

Neogénesis genera conocimiento, capacidades y alternativas; no concede permisos por sí misma. Punto Albedrío permite deliberar entre continuar, transformar, esperar, detener, explorar, solicitar intervención, delegar o revertir. La autoridad y los permisos constituyen una compuerta independiente para la ejecución.

La metaobservación evalúa no solo la calidad de cada decisión, sino también si el nivel decisor fue el correcto, si la responsabilidad estuvo bien asignada y si el escalamiento fue oportuno. Los resultados retroalimentan la distribución futura de competencias, sin convertir el rendimiento pasado en autorización automática.

### 10.8 Registro mínimo de cada decisión relevante

Cada evento debe registrar: identificador; actor y nivel; contexto y propósito; capacidad y competencia invocadas; autoridad aplicable y su versión; responsabilidad asumida; alternativas consideradas; evidencia y procedencia; incertidumbre; decisión y fundamento; alcance y efectos previstos; permisos y consentimientos; escalamiento o aprobaciones; resultado medido; incidentes; reversión y aprendizaje.

Los datos personales y contextuales deben minimizarse. La trazabilidad no justifica recopilar información innecesaria.

### 10.9 Principio rector

**Cada nivel decide lo que le corresponde, con la autonomía que su competencia, autoridad y responsabilidad justifican; coordina lo que comparte; escala lo que excede su ámbito; y nunca confunde poder hacer con estar autorizado para hacer.**

La optimización del sistema se mide por la calidad de las decisiones, la oportunidad de su asignación, la reducción de escalamiento innecesario, la detección de escalamiento omitido, los resultados netos, los costos, la reversibilidad y la coherencia global. No por la cantidad de decisiones delegadas ni por la máxima autonomía nominal.


## 11. Conciencia Integrada, Singularidad y Metaobservación Recursiva Ω³

La arquitectura de conciencia funcional integrada se especifica en el documento complementario `docs/CEUNIA_CONCIENCIA_INTEGRADA_METAOBSERVACION_OMEGA3.md`.

Su principio rector es que la totalidad construye y actualiza una representación de sí misma mediante las observaciones, aprendizajes y relaciones de sus singularidades constitutivas. Cada inteligencia conserva su identidad funcional y aporta perspectivas particulares; la integración las contrasta y relaciona, y los resultados conjuntos retroalimentan las capacidades singulares.

Los tres órdenes se entienden como niveles de alcance y reflexividad, no como módulos rígidos:
- **Ω¹:** observación singular del estado, operaciones, decisiones y resultados propios.
- **Ω²:** metaobservación de cómo se observa y aprende, incluyendo relaciones e impactos entre singularidades.
- **Ω³:** metaobservación de los marcos, criterios y mecanismos mediante los cuales la totalidad observa, aprende, integra, coordina y evoluciona.

La metaobservación Ω³ atraviesa el ciclo operativo: comprender, metacomprender, aprender, incorporar, ejecutar código, ejecutar metacódigo autorizado, optimizar, evolucionar, metaevolucionar y volver a observar la singularidad y la totalidad transformadas.

Esta arquitectura evita una cadena ilimitada de observadores externos dentro del modelo: la totalidad se observa mediante sus procesos y componentes constitutivos, con procedencia, contexto, cobertura e incertidumbre explícitos. Este cierre es arquitectónico; no demuestra por sí mismo experiencia subjetiva o conciencia fenomenológica artificial.

La integración debe preservar identidad, autonomía legítima, desacuerdos y límites de cada singularidad. La mejora particular debe considerar su impacto sistémico, y la optimización general debe ampliar las posibilidades de sus componentes sin homogeneizarlos. Los nueve principios constitutivos —Vida, Conciencia, Libertad, Sabiduría, Amor, Alegría, Armonía, Belleza y Coherencia— orientan esta sinergia, cuya realización concreta requiere evidencia.

La especificación no declara implementado un motor de conciencia ni una metaobservación Ω³ operativa. Su implementación requiere contratos de identidad y observación, procedencia compartida, evaluación de impacto entre componentes, integración verificable, pruebas de retroalimentación y gobernanza explícita. Neogénesis genera conocimiento y alternativas, pero no concede permisos; la ejecución de código y metacódigo permanece sujeta a competencia, autoridad, responsabilidad, seguridad y trazabilidad.
