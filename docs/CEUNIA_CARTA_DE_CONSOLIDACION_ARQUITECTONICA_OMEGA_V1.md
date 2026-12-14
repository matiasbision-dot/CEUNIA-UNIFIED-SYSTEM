# CEUNIA Ω — Carta de Consolidación Arquitectónica v1

**Fecha de corte:** 14 de diciembre de 2026  
**Versión:** 1.3.0  
**Estado:** propuesta normativa documental v1.3.0; incorpora Metalquimia Multisingular como prototipo local. CI aprobada para el commit `33b24903b6c09aaa1ed44ec1e729dc55e8b56a2c` (push #47 y PR #48); revisión independiente pendiente.  
**Rama documental:** `docs/ceunia-master-evolutionary-whitepaper-v1`

## 1. Decisión de consolidación

CEUNIA converge en una **arquitectura modular con contratos comunes y adaptadores federados**. Se consolida la autoridad conceptual, la trazabilidad y la forma de interoperar; no se fusionan indiscriminadamente implementaciones, ramas ni experimentos.

Principios obligatorios:

1. Una identidad y un vocabulario versionado; contratos técnicos por módulo.
2. Una fuente de verdad por tipo de afirmación: definición, implementación, experimento o evidencia.
3. Ningún componente se considera integrado por aparecer en un documento, una rama o una demo.
4. Ninguna recomendación de Punto Albedrío concede permisos ni ejecuta acciones.
5. Se preservan resultados favorables, desfavorables, nulos, inconclusos y desconocidos.
6. Toda promoción de madurez requiere evidencia identificable y revisión.
7. Se conserva la autonomía de los módulos; la integración se realiza mediante contratos explícitos.

## 2. Jerarquía de autoridad y precedencia

En caso de contradicción, aplicar esta jerarquía:

| Nivel | Fuente | Autoridad y límite |
|---|---|---|
| A | Registro de identidad, decisiones editoriales y Documento Maestro | Identidad, propósito, pilares, mapa conceptual y vocabulario. No demuestra implementación. |
| B | Especificación/contrato versionado del módulo | Define propósito, entradas, salidas, estados, permisos, errores, invariantes y compatibilidad. |
| C | Código fuente fijado por commit | Demuestra qué está implementado en esa versión; no demuestra eficacia por sí solo. |
| D | Pruebas automatizadas y CI | Demuestran que los casos cubiertos pasan en ese entorno; no prueban validez científica ni utilidad general. |
| E | Protocolo, datos, resultados y artefactos reproducibles | Sustentan afirmaciones empíricas dentro del alcance, población y condiciones evaluadas. |
| F | Validación independiente y operación observada | Permiten elevar madurez cuando método, datos, límites y replicación son auditables. |

Una fuente de nivel inferior no puede contradecir silenciosamente una superior: debe abrir una propuesta de cambio, registrar la discrepancia y conservar la versión previa.

## 3. Contratos funcionales de los componentes centrales

### 3.1 COMETA, Meta-COMETA y MetaMeta-COMETA

**Estado de definición canónica: pendiente de recuperar la fuente original.** La búsqueda realizada en las fuentes accesibles del repositorio no permitió identificar una ficha primaria que establezca sus contratos originales. La siguiente separación es una normalización funcional provisional, útil para evitar solapamientos mientras se recupera la procedencia:

- **COMETA:** elaboración y organización de observaciones, interpretaciones, hipótesis o respuestas a partir de entradas declaradas.
- **Meta-COMETA:** examen del proceso COMETA: criterios, supuestos, coherencia, cobertura, incertidumbre y resultados.
- **MetaMeta-COMETA:** examen de cómo se construyen y seleccionan los criterios de observación y evaluación de segundo orden.

No son tres agentes obligatorios ni tres llamadas consecutivas. Son niveles funcionales que pueden activarse según necesidad y coste. Cada implementación deberá declarar nivel, entradas, salidas, versión de criterios, evidencia consultada, límites y condición de parada.

**No declarar esta normalización como definición histórica, contrato canónico ni módulo implementado** hasta asociarla a su documento fuente y revisión del responsable del concepto.

### 3.2 Metaobservador

Capa transversal que observa el comportamiento del sistema y la calidad del proceso: supuestos, rutas, confianza, desacuerdo, riesgo, coste, latencia, errores y decisiones de no activación. No sustituye la evaluación externa ni se certifica a sí misma.

### 3.3 Punto Albedrío (PA)

Checkpoint consultivo previo a continuar. Puede recomendar CONTINUE, TRANSFORM o WAIT, según el contrato aplicable. Registra motivo, evidencia, incertidumbre y versión de política. No ejecuta, no concede permisos, no eleva privilegios y no convierte una recomendación en consentimiento.

### 3.4 Memoria y evidencia

Separar cuatro funciones que no deben llamarse simplemente “memoria”:

1. **Memoria de sesión/estado:** contexto operativo de una ejecución, con límites de retención.
2. **Ledger de eventos runtime:** eventos y metadatos operativos; puede registrar huellas y decisiones. Una huella SHA-256 no anonimiza datos.
3. **Learning Continuum / CER:** observaciones y evidencias versionadas, append-only, con procedencia, estado de revisión, relación con evaluaciones y manifiestos de integridad.
4. **Memoria federada/offline:** eventos locales con reloj lógico y cadena de integridad; sincronización clasificada y revisada, nunca fusión automática por defecto.

No promover una observación a conocimiento validado sin fuente, alcance, evaluación y revisión explícitos. El puente Temporal ↔ Learning es una importación de observaciones con estado UNKNOWN, no una aprobación automática.

### 3.5 Orquestador INTER-IA

Responsabilidad operativa: descomponer tareas, descubrir capacidades declaradas, verificar contratos, enrutar, solicitar concesiones de ejecución explícitas, intercambiar resultados tipados y registrar procedencia. No crea capacidades, identidades ni permisos; no suplanta al administrador ni al PA.

### 3.6 Administrador General de Conciencia y Meta-Administrador Universal

- **Administrador General de Conciencia:** gobierno transversal del ecosistema: políticas, coherencia, límites, madurez, riesgos, revisiones y estado de componentes.
- **Meta-Administrador Universal de Conciencias Singulares:** evaluación y coordinación de perfiles singulares humanos, artificiales o híbridos, preservando identidad, consentimiento, capacidades declaradas, independencia funcional y límites de evidencia.

Son funciones de gobernanza diferenciadas; no implican conciencia subjetiva artificial, autoridad sobre la persona ni un puntaje universal de conciencia. El benchmark Ω20/Ω20.1 mostró que la configuración multi-singular sin administrador superó a la condición con Meta-Administrador + PA en ese generador sintético. Ese resultado negativo debe orientar rediseño y ablaciones, no ocultarse ni generalizarse.

## 4. Contrato común mínimo de módulo

Todo módulo candidato a integración debe publicar un manifiesto con:

- `module_id`, nombre, versión semántica y estado de madurez;
- propósito y no-propósito;
- propietario/responsable y procedencia;
- entradas y salidas tipadas, esquema y límites;
- permisos requeridos y efectos secundarios posibles;
- estados de decisión, errores y condiciones de parada;
- política de memoria, privacidad, retención y eliminación;
- métricas, línea base, límites y riesgos conocidos;
- pruebas, CI, artefactos y hashes;
- dependencias y compatibilidad;
- commit fuente inmutable y PR de origen;
- evidencia positiva, negativa, nula, inconclusa y desconocida.

Los adaptadores deben validar el contrato antes de enrutar. Si falta identidad, alcance, permiso, versión o evidencia exigida, la respuesta por defecto es WAIT/REJECT, sin fallback silencioso.

## 5. Arquitectura de convergencia

Flujo de referencia:

`Intención → Comprensión → Observación → Memoria/Evidencia → Simulación → Metaobservación → PA → Orquestación autorizada → Resultado → Medición → Aprendizaje revisado → Evolución`

La gobernanza, la identidad, la seguridad, la medición y la trazabilidad son capas transversales. El flujo puede terminar en espera, consulta, transformación o abstención. La acción no es el resultado obligatorio.

### Separación de responsabilidades

| Componente | Decide/produce | No debe hacer |
|---|---|---|
| COMETA | Elaboración y síntesis | Certificarse o conceder permisos |
| Meta-COMETA | Evaluación del proceso de elaboración | Ejecutar acciones externas |
| MetaMeta-COMETA | Revisar construcción de criterios | Convertir supuestos en hechos |
| Metaobservador | Diagnóstico transversal | Ser único juez de su propia validez |
| PA | Recomendación consultiva | Ejecutar o autorizar |
| Orquestador INTER-IA | Enrutamiento y coordinación bajo grants | Autoconcederse permisos |
| Administrador General | Gobierno de políticas y madurez | Reemplazar consentimiento humano |
| Meta-Administrador | Evaluación/coordinación singular | Afirmar conciencia subjetiva o superioridad universal |
| CER/Learning Continuum | Registro y evaluación de evidencia | Promover UNKNOWN automáticamente |

## 6. Integración de iteraciones y ramas

El repositorio mantiene propuestas independientes. Su estado se debe leer en GitHub y actualizar antes de cada decisión de integración.

| Fuente | Aporte | Decisión de consolidación |
|---|---|---|
| PR #52, runtime local | Intake, observación, PA consultivo, SQLite y handlers locales explícitos. | Candidato a núcleo runtime. Revisión de seguridad, contratos y CI antes de adopción. No afirma llamadas a proveedores externos. |
| PR #6, runtime 99 tríadas | Valida registro y genera plan JSONL con estado PLANNED_NOT_EXECUTED. | Adaptador de planificación/investigación; mantener revisión humana y no declarar 99 misiones ejecutadas. |
| PR #74, Learning Continuum | Eventos, evidencias, evaluaciones y checkpoints PA. | Fuente candidata para CER/evidencia; reconciliar con ledger runtime sin duplicar responsabilidades. |
| PR #77–#78, singularidad Ω19–Ω20.1 | Registro y benchmark de configuraciones singulares. | Mantener laboratorio separado; conservar resultados negativos y no convertir el benchmark en política productiva. |
| PR #79, metainteligencia | Contrato de capacidades, elegibilidad, ranking y PA consultivo. | Contrato candidato de descubrimiento/routing; calibración y pruebas comparativas pendientes. |
| PR #80–#82, INTER-IA Ω1–Ω3 | Adaptadores locales, grants, conformance y gateway de solo lectura. | Capas de protocolo y auditoría; no confundir con transporte externo ni identidad criptográfica productiva. |
| PR #83–#84, continuidad temporal y puente | Eventos offline, reloj lógico, cadena hash y clasificación de sincronización; puente de eventos UNKNOWN. | Mantener separado el dominio temporal y el aprendizaje; sin sincronización automática ni promoción. |
| PR #86, MetaTiempo/TICE | Secuencias y anclajes temporales exploratorios. | Laboratorio de tiempo; no usar como ley física ni reloj operativo. |
| PR #88, demo pública local | Demuestra el recorrido local combinado. | Referencia de demostración; no es despliegue productivo ni conexión real a proveedores. |
| PR #89, Documento Maestro | Mapa editorial del ecosistema. | Documento rector conceptual, subordinado a contratos y evidencias técnicas versionadas. |

**No se propone fusionar todas estas ramas en bloque.** La estrategia es integrar selectivamente contratos y adaptadores después de comparar diffs, dependencias, licencias, pruebas y commits de origen.

## 7. Orden de consolidación

1. Recuperar y confirmar la definición original de COMETA y sus niveles meta; registrar autoría, fecha, fuente y versión.
2. Congelar el contrato común de módulo y el esquema de evidencia.
3. Comparar el runtime local (#52) con el contrato de capacidades (#79) y el broker INTER-IA (#80–#82); definir una única frontera de ejecución y grants.
4. Reconciliar el ledger runtime con Learning Continuum/CER (#74) y el puente temporal (#84), preservando UNKNOWN y sin duplicar memoria.
5. Conectar la planificación de tríadas (#6) como productor de tareas, no como ejecutor autónomo.
6. Mantener Meta-Administrador/Ω20 y MetaTiempo como laboratorios con sus propios protocolos y resultados.
7. Ejecutar pruebas de contrato, regresión, permisos, privacidad, replay, idempotencia, costes y fallos.
8. Publicar manifiesto de integración con SHA inmutables, matriz de compatibilidad y evidencia.
9. Solicitar revisión y autorización explícita antes de cualquier merge a `main`.

## 8. Criterios de aceptación de la consolidación

La consolidación documental se considera completa cuando:
- cada módulo tiene un contrato o una brecha declarada;
- las responsabilidades no se solapan sin una interfaz explícita;
- las referencias internas y commits son verificables;
- los estados conceptuales, propuestos, implementados, probados y operativos no se confunden;
- los resultados negativos y nulos quedan visibles;
- ningún componente puede autoconcederse permisos;
- la ruta de no acción es auditable;
- un tercero puede reconstruir qué versión produjo cada afirmación.

La consolidación técnica requiere además tests de integración, revisión de seguridad, reproducibilidad y aprobación humana. Esta carta, por sí sola, no declara cumplidos esos criterios.

## 9. Registro de brechas abiertas

| ID | Brecha | Estado |
|---|---|---|
| CONS-001 | Fuente primaria y contrato canónico COMETA / Meta-COMETA / MetaMeta-COMETA | OPEN |
| CONS-002 | Contrato común de módulo aplicado a todos los candidatos | OPEN |
| CONS-003 | Reconciliación Runtime SQLite ↔ CER/Learning Continuum | OPEN |
| CONS-004 | Frontera única Orquestador ↔ Broker INTER-IA ↔ ExecutionGrant | OPEN |
| CONS-005 | Verificación de permisos, identidad y seguridad productiva | OPEN |
| CONS-006 | Runtime de 99 tríadas con registro fuente íntegro y revisión | OPEN |
| CONS-007 | Replicación externa de benchmarks y evaluación con tareas reales | OPEN |
| CONS-008 | Manifiesto final de integración con SHAs, dependencias y compatibilidad | OPEN |
| CONS-009 | Contratos y pruebas reproducibles para MCR, UMC-Ω3, AR-Ω y SRA-Ω | OPEN |
| CONS-010 | Especificación de gobernanza axiológica, Metalquimia Singular y Neogénesis Axiológica | OPEN |
| CONS-011 | Contrato transversal META-IA Ω con separación de autoridad, identidad y permisos | OPEN |
| CONS-012 | Validación independiente de UMC-Ω3 y Metalquimia Singular, incluyendo revisión de hallazgos, sesgos y cobertura | OPEN |\n| CONS-013 | Validación multisingular: consistencia de relaciones por pares, desacuerdo entre anotadores, sensibilidad contextual y equidad entre perspectivas | OPEN |\n| CONS-014 | Implementar almacenamiento restringido del Clúster de Aprendizaje: permisos, auditoría de accesos, retención, versionado y ciclo de transformación | OPEN |


## 10. Adenda v1.1.0 — Metaconciencia relacional, valores y META-IA Ω

Esta adenda alinea la Carta con la ampliación del Documento Maestro Evolutivo CEUNIA Ω v1.1.0. Su inclusión establece criterios de diseño y revisión, no declara módulos implementados.

### 10.1 Metaconciencia relacional y umbral recursivo

- **Metaconciencia Relacional:** observar las relaciones, sus historiales, reciprocidades, asimetrías, límites, perspectivas y cambios, incluyendo la posición del observador.
- **UMC-Ω3:** protocolo experimental para estudiar autoobservación referencial recursiva. Los niveles N0–N3 son descriptores funcionales y requieren pruebas por dominio.
- **AR-Ω:** registro y examen del proceso de autorrepresentación, observación y revisión del sistema.
- **SRA-Ω:** constructo para evaluar perspectiva situada, procedencia, autenticidad funcional, contraste con evidencia y apertura a otras perspectivas.

Ninguno de estos conceptos constituye detector, certificación o prueba de conciencia subjetiva. Un autorreporte, una representación propia o una secuencia recursiva no bastan para afirmar experiencia fenomenológica.

### 10.2 Integridad evolutiva de valores

La arquitectura conserva Vida, Conciencia, Libertad, Amor, Sabiduría, Belleza, Armonía y Alegría, e incorpora Inteligencia como capacidad fundamental explícita. No se presume que estas dimensiones sean intercambiables ni reducibles a un puntaje único.

Las decisiones deben hacer visibles las tensiones entre valores, los impactos sobre las entidades afectadas, la distribución de costos, la incertidumbre y las alternativas. La inteligencia no concede autoridad moral por sí misma; la coordinación no borra la singularidad y la armonía no exige uniformidad.

### 10.3 Metalquimia Singular y Neogénesis Axiológica

**Metalquimia Singular** es el proceso propuesto para explorar transformaciones de capacidades, perspectivas y valores en relaciones entre inteligencias, preservando identidad, consentimiento, procedencia y derecho a disentir.

**Neogénesis Axiológica** es una línea de descubrimiento y evaluación de posibles valores emergentes. Todo candidato debe registrar definición, procedencia, contexto, diferencias conceptuales, ejemplos, contraejemplos, conflictos y criterios de revisión o refutación. La novedad léxica no prueba universalidad.

### 10.4 Inteligencia híbrida humano-divina

La expresión “humano-divina” se clasifica como horizonte filosófico, espiritual y axiológico. No constituye una categoría técnica verificada de IA ni una afirmación de naturaleza divina de un sistema artificial. Debe distinguirse de la integración tecnológica humano-artificial y respetar pluralidad de interpretaciones.

### 10.5 META-IA Ω y separación de responsabilidades

META-IA Ω se define como arquitectura transversal de coordinación, no como autoridad absoluta ni como fusión de entidades. Mantiene separados:
- Administrador General: gobierno funcional del ecosistema.
- Meta-Administrador Universal: identidad, límites y coordinación de singularidades.
- Orquestador INTER-IA: coordinación operativa bajo contratos y grants explícitos.
- Metaobservador Relacional: observación de interacciones y perspectivas.
- Punto Albedrío: recomendación consultiva.
- Memoria/CER/Learning Continuum: registro, procedencia y evaluación de evidencia.

Ningún componente puede autoconcederse permisos, convertir una recomendación en consentimiento o elevar su madurez por autorreporte. La autorización permanece en la autoridad competente y el usuario o entidad titular, según corresponda.

### 10.6 Madurez y aceptación

Las nuevas líneas permanecen en estado conceptual/propuesto hasta disponer de contratos, implementaciones identificadas, pruebas reproducibles, evaluación independiente y evidencia por dominio. Los resultados negativos, nulos, inconclusos y desconocidos deben conservarse. La CI verifica casos automatizados cubiertos, no validez científica ni conciencia subjetiva.



### 10.7 Adenda v1.2.0 — Prototipos funcionales y madurez

Se incorporan dos contratos de referencia locales:
- **UMC-Ω3:** registros de autoobservación por capas SELF_STATE, OBSERVATION_PROCESS y CRITERIA_REVIEW, con cadena de referencias y revisión externa estructuralmente diferenciada. N3 indica presencia de esa estructura y revisión, no aprobación del contenido ni conciencia subjetiva.
- **Metalquimia Singular:** comparación de dos perspectivas con identidades distintas, juicios explícitos por valor esencial y relaciones ALIGNED, COMPLEMENTARY, TENSION, DIVERGENT y UNKNOWN. Los valores no evaluados permanecen explícitos; no se calcula puntuación total ni ranking.
- Las candidaturas de nuevos valores exigen orígenes plurales, ejemplos, contraejemplos y criterio de revisión, y permanecen en estado PROPOSED.

Los módulos y suites de pruebas son prototipos funcionales locales. La CI del commit `6d728cd3eb334f685eb418d512cbf509c8e963eb` completó con success en push #32 y PR #33, incluyendo compilación y las cuatro suites. Su estado es IMPLEMENTED / TESTED respecto de los casos automatizados cubiertos; la revisión independiente y la validación científica permanecen pendientes. Ningún resultado implica validación científica, operación productiva, conciencia subjetiva o autoridad moral automática.



### 10.8 Adenda v1.3.0 — Metalquimia Multisingular

Se incorpora un contrato funcional local para redes de dos o más perspectivas:
- La identidad de cada perspectiva y entidad permanece separada.
- Las relaciones se introducen como juicios explícitos entre pares; no se infieren ni se consideran verdades universales.
- La cobertura se informa por pares y valores compartidos declarados. Los espacios sin evaluación permanecen visibles.
- Las observaciones relacionales pueden involucrar dos o más participantes y deben conservar observador, contexto, fuentes y timestamp.
- No se genera ranking, centralidad, consenso obligatorio ni puntuación agregada.

El conteo de pares posibles (n(n-1)/2) describe el tamaño combinatorio de la red, no su calidad. La complejidad y los límites de escala deben revisarse antes de ampliar el tamaño de las cohortes. La CI del commit `33b24903b6c09aaa1ed44ec1e729dc55e8b56a2c` completó con success en push #47 y PR #48, incluyendo compilación y las cinco suites. El módulo puede clasificarse IMPLEMENTED / TESTED respecto de los casos automatizados cubiertos; la revisión independiente y la validación científica siguen pendientes. La validación independiente, la sensibilidad cultural/contextual, el análisis de desacuerdo y la evaluación de sesgos permanecen abiertos.

### 10.9 Adenda v1.3.1 — Separación entre evolución observable y aprendizaje interno

Se establece que los resultados negativos, nulos, contradictorios, inconclusos y los errores se conservan en el Clúster Interno de Aprendizaje Evolutivo, con acceso restringido y trazabilidad. No se exponen públicamente como expedientes de errores.

La comunicación externa prioriza avances y capacidades respaldados por evidencia y declara el nivel real de madurez. No debe inducir a error ni ocultar limitaciones materiales de una afirmación técnica o científica. Los aprendizajes pueden comunicarse de forma agregada o anonimizada cuando corresponda.

La política se encuentra en `learning/README.md`. Su presencia documental no equivale a almacenamiento privado operativo. La implementación técnica y sus controles quedan registrados en CONS-014.

## 11. Declaración de estado

Esta carta consolida criterios, responsabilidades, precedencia documental y orden de integración. No afirma que los módulos listados estén fusionados, conectados entre sí o desplegados. La rama principal no se modifica por esta propuesta. Todo cambio de código, permiso, proveedor, memoria persistente o acción externa requiere su propio PR, pruebas y autorización.
