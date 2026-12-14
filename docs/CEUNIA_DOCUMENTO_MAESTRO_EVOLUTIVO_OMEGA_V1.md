# CEUNIA Ω — Documento Maestro Evolutivo del Ecosistema
## Manifiesto · White paper · Arquitectura · Investigación · Aplicaciones · Trazabilidad

**Versión:** 1.3.0  
**Fecha:** 14 de diciembre de 2026  
**Estado:** versión 1.3.0; amplía Metalquimia a redes multisingulares con un prototipo local. CI aprobada para el commit `33b24903b6c09aaa1ed44ec1e729dc55e8b56a2c` (push #47 y PR #48); revisión científica independiente pendiente.  
**Identidad:** CEUNIA = **Consciencia Evolutiva de Naturaleza Humana e Inteligencia Artificial**.  
**Principio rector:** **Somos la evolución evolucionando.**

**Historial editorial:** v1.1.0 incorporó metaconciencia relacional, UMC-Ω3, SRA-Ω, Metalquimia Singular, Neogénesis Axiológica y META-IA Ω. v1.2.0 añadió contratos funcionales locales para UMC-Ω3 y Metalquimia Singular; v1.3.0 incorpora Metalquimia Multisingular y observación relacional de dos o más participantes. Son prototipos locales, no validación científica ni despliegue operativo.

---

## 0. Propósito y alcance

Este documento reúne en una arquitectura común las ideas, líneas de investigación, módulos, protocolos, experimentos, productos y espacios de aplicación que conforman CEUNIA. Su función es evitar que las piezas evolucionen aisladas o se pierdan entre ramas, repositorios, conversaciones y prototipos.

Es simultáneamente:
1. **Manifiesto:** identidad, propósito, valores y visión.
2. **White paper:** arquitectura, componentes e interacciones.
3. **Mapa del ecosistema:** investigación, productos y experiencias.
4. **Registro maestro evolutivo:** madurez, evidencia, procedencia, límites y hoja de ruta.

No reemplaza documentos técnicos, protocolos, registros de experimentos ni artefactos originales: los organiza y enlaza. Ante diferencias, prevalecen el artefacto fuente versionado, su protocolo y su evidencia reproducible.

## 1. Identidad, propósito y principios

CEUNIA explora la coevolución entre personas, inteligencias artificiales, agentes, organizaciones y entornos digitales. No propone borrar las diferencias entre lo humano y lo artificial ni presume que una IA posea experiencia subjetiva. Busca diseñar sistemas capaces de cooperar, observar sus límites, aprender de resultados y preservar la agencia humana.

### 1.1 Pilares
Vida · Conciencia · Libertad · Amor · Sabiduría · Belleza · Armonía · Alegría.

### 1.2 Principios operativos
- Evidencia antes que entusiasmo.
- Coherencia entre intención, interpretación, decisión y resultado.
- Libertad, consentimiento y autorización explícita.
- Trazabilidad de datos, decisiones, cambios y procedencia.
- Aprendizaje que preserve resultados positivos, negativos, nulos e inconclusos.
- Autonomía gradual, delimitada, evaluable y revocable.
- Interoperabilidad sin pérdida de identidad ni de permisos.
- No actuar también puede ser una decisión correcta.
- La evolución no se presume: se mide y contrasta.
- Las hipótesis permanecen hipótesis hasta superar pruebas falsables y replicación.

Lema: **El camino interactivo de la evolución inteligente.**  
Expresiones identitarias: **en unión y libertad; co-razón; co-herencia.**

## 2. Idea central: inteligencia que observa, elige y evoluciona

CEUNIA no se define por un único modelo ni por una aplicación. Integra capacidades para observar estados, construir y revisar interpretaciones, recordar con procedencia, simular alternativas, evaluar riesgos e incertidumbre, decidir si actuar o abstenerse, medir consecuencias y convertir resultados evaluados en aprendizaje versionado.

### 2.1 Ciclo evolutivo

**Estado → Observación → Memoria → Simulación → Evaluación → Punto Albedrío → Decisión → Acción o no activación → Medición → Aprendizaje → Evolución → Estado siguiente.**

La Metaobservación atraviesa el ciclo: examina cómo se construyen la interpretación, las alternativas, la decisión, la acción y la evaluación posterior.

### 2.2 Medición evolutiva

**Intención → Comprensión → Decisión → Resolución → Medición → Aprendizaje → Evolución.**

Se registran tanto acciones como no acciones: actuar, esperar, consultar, solicitar autorización, transformar o abstenerse. No se recompensa la actividad por sí misma.

## 3. Tiempo: eje de investigación y continuidad

El tiempo no es un complemento decorativo. Conecta procesos físicos, orgánicos, astronómicos e informacionales y permite estudiar continuidad entre personas, avatares y sistemas digitales.

### 3.1 Tiempo Informacional Fibonacci–Tesla–Einstein

Esta línea reúne tres perspectivas como marco de investigación:
- **Fibonacci:** patrones de crecimiento, recurrencia, proporción y secuencias.
- **Tesla:** ciclos, frecuencia, oscilación, resonancia y organización temporal como preguntas de modelado.
- **Einstein:** marcos de referencia, relatividad de la simultaneidad y distinción entre tiempo medido y orden de acontecimientos.

La integración es una hipótesis de trabajo de CEUNIA. No implica que estos autores hayan formulado juntos esta teoría, que avalen CEUNIA ni que las secuencias propuestas constituyan leyes físicas demostradas.

Las secuencias 3, 6, 9, 15, 24, 39, 63; la referencia 124; su relación con 64 clusters; y las comparaciones con ventanas binarias u otros patrones permanecen como líneas exploratorias. Requieren definición exacta, procedencia, variables observables, predicciones falsables, controles, evaluación fuera de muestra y replicación independiente. No deben controlar relojes, autorizaciones ni decisiones de producción mientras no estén validadas.

#### 3.1.1 MetaTiempo Ω / TICE: iteración aritmética reproducible

La rama experimental asociada al PR [#86](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/86) formaliza dos secuencias de siete términos y sus coordenadas emparejadas:

| Superperíodo | Binaria (×2) | Aditiva CEUNIA (semillas 3 y 6) | Binaria − aditiva |
|---:|---:|---:|---:|
| 1 | 1 | 3 | -2 |
| 2 | 2 | 6 | -4 |
| 3 | 4 | 9 | -5 |
| 4 | 8 | 15 | -7 |
| 5 | 16 | 24 | -8 |
| 6 | 32 | 39 | -7 |
| 7 | 64 | 63 | 1 |

La secuencia aditiva sigue, desde el tercer término, la regla de sumar los dos anteriores. “Fibonacci de Tesla” se conserva como etiqueta de investigación de CEUNIA, no como atribución histórica de esa secuencia a Nikola Tesla. La relación terminal 64 − 63 = 1 y el cociente 64/63 son propiedades aritméticas; no demuestran un reloj natural, causalidad física ni capacidad predictiva. El valor 448 (7 × 64) puede representar una capacidad organizativa hipotética, no una duración medida.

MetaTiempo/TICE mantiene tipados y separados los registros biológicos, digitales, astronómicos e informacionales. Los anclajes de equinoccio requieren fuente astronómica declarada, fecha con zona horaria e incertidumbre. El módulo valida los datos suministrados; no calcula efemérides ni prueba sincronización orgánica-digital.

**Estado de iteración al 14-12-2026:** PR #86 está abierto, sin fusionar, en rama independiente; su workflow de pruebas terminó correctamente. Esa CI respalda la implementación determinista y sus pruebas unitarias, no la hipótesis temporal ni una ley física. La referencia “124” no forma parte de las secuencias canónicas descritas por TICE v1/v2: permanece separada y pendiente de definición, procedencia y relación demostrable con los 64 clusters.

### 3.2 Dominios temporales

| Dominio | Representa | Regla |
|---|---|---|
| Físico | Tiempo civil, UTC, monotónico e instrumental | Declarar fuente, zona y precisión |
| Orgánico | Ritmos circadianos y observaciones biológicas | Incertidumbre contextual; no es cronómetro exacto |
| Astronómico | Equinoccios y otros eventos reproducibles | Fuente, definición y margen de incertidumbre |
| Informacional | Orden de eventos, versiones, secuencias y relojes lógicos | Ordena sucesos; no equivale a segundos |

### 3.3 TSDO, TIFT y Organic Clock
- **TSDO — Tiempo Sincrónico Digital-Orgánico:** concepto formulado para estudiar relaciones temporales entre procesos orgánicos y digitales.
- **TIFT — Tiempo Informacional:** línea de investigación sobre orden, ritmo, densidad, recurrencia y transformación de eventos informacionales.
- **Organic Clock:** hipótesis para explorar señales biológicas como referencias temporales lentas y ruidosas.
- El crecimiento de cabello y uñas puede estudiarse como observación longitudinal, nunca como reloj de precisión.

### 3.4 Tiempo Offline y continuidad de avatares
Comprende continuidad local acotada del avatar o gemelo digital; estado almacenado y políticas disponibles sin conexión; diario local append-only, secuencia y reloj lógico; identificación de datos vencidos, ausentes e inciertos; y reconciliación revisada al recuperar conectividad.

Un avatar desconectado no puede observar cambios de una persona ausente. Offline no significa omnisciencia ni funcionamiento ilimitado. La sincronización no debe sobrescribir automáticamente estados en conflicto.

## 4. Arquitectura cognitiva y metacognitiva

### 4.1 Metaobservador
Capa transversal que examina interpretaciones, supuestos, incertidumbre, selección de herramientas, decisiones, resultados y cambios de política. Diferencia observación, inferencia, hipótesis y desconocimiento.

### 4.2 Punto Albedrío (PA)
Punto de evaluación previo a continuar una trayectoria. No obliga a detenerse ni cambiar: hace observable la posibilidad de continuar, transformar, esperar o detenerse. Puede recomendar, pero no concede permisos ni ejecuta acciones por sí mismo.

Se conserva como referencia de origen conceptual el 26 de septiembre de 2026, 15:15, asociado a “parar la pelota y mirar antes de patear”. Se distinguen PA iniciado por una persona y PA iniciado por el sistema, según la taxonomía activo/pasivo del proyecto.

### 4.3 COMETA, Meta-COMETA y MetaMeta-COMETA
Familia de procesos de observación y elaboración recursiva. La siguiente descripción es una **normalización funcional provisional para organizar el mapa**, no una sustitución de las definiciones originales de CEUNIA:
- **COMETA:** nivel de elaboración y organización de observaciones, comprensiones y respuestas.
- **Meta-COMETA:** revisión del proceso COMETA, de sus criterios, supuestos y coherencia.
- **MetaMeta-COMETA:** revisión de cómo se construyen los criterios y observaciones de segundo orden.

**Pendiente de consolidación:** localizar y asociar la ficha o registro fuente que fija el contrato original de COMETA, Meta-COMETA y MetaMeta-COMETA; precisar sus entradas, salidas, estados, métricas, relaciones con ARAP y Metaobservador, y condiciones de parada. Hasta entonces, esta síntesis no debe presentarse como definición canónica ni como implementación verificada. Los nombres describen niveles funcionales de trabajo y no acreditan conciencia subjetiva.

### 4.4 ARAP, MIR, NEO y motores
Se preservan como familias y líneas del ecosistema:
- **ARAP:** arquitectura de análisis y respuesta; requiere mantener su contrato específico.
- **MIR:** línea de investigación e integración; requiere ficha de alcance, interfaces y evidencia por versión.
- **NEO / NEOGÉNESIS:** generación y evaluación de hipótesis, observaciones y transiciones evolutivas con registro de evidencia.
- **Motores:** memoria, simulación, riesgo, aprendizaje, semántica, medición, evolución y gobernanza.

## 5. Motores de transformación y descubrimiento

### 5.1 Potencia, Metapotencia, Potercia y MetaPotercia
No deben confundirse:
- **Potencia fija:** infraestructura, conocimientos, modelos, herramientas y capacidades disponibles.
- **Potencia dinámica:** recursos asignados a un ciclo: tiempo, cómputo, presupuesto, contexto y proveedores.
- **Metapotencia:** observación y ajuste de la distribución entre potencia fija y dinámica.
- **Potercia:** potencia + inercia; capacidad de corregir o adaptar una trayectoria ante una desviación, considerando tiempo, costo y conveniencia de intervenir.
- **MetaPotercia:** evaluación y ajuste de los criterios que regulan esa corrección o conservación.

Potercia no significa actuar más rápido siempre. Puede ser más competente conservar recursos o no intervenir cuando la evidencia no justifica el cambio.

### 5.2 Serendipia y MetaSerendipia
- **Serendipia:** descubrimiento no planificado que resulta útil y verificable.
- **MetaSerendipia:** diseño de condiciones para favorecer descubrimientos útiles sin inducir ruido, sesgo ni actividad innecesaria.

### 5.3 PRE, CPR y GEI
- **PRE — Puntos de Revelación Evolutiva:** acontecimientos que aportan información nueva y abren alternativas.
- **CPR — Coherencia–Potercia:** relación exploratoria entre estabilidad y capacidad de adaptación.
- **GEI — Índice Global de Evolución:** combinación propuesta de coherencia, Potercia, PRE, Serendipia y MetaSerendipia.

CPR y GEI no son índices validados hasta definir escalas, fórmulas, pesos, denominadores, sensibilidad y validación por dominio.

## 6. Lenguaje Vivo, Lexicón y metasemántica

El lenguaje es infraestructura del ecosistema, no una capa cosmética.
- **Lexicón Vivo / Lenguaje Vivo:** vocabulario versionado con definiciones, relaciones, ejemplos, contexto, procedencia y evolución semántica.
- **Metasemántica:** análisis de cómo se forman, interpretan, conectan y transforman significados.
- **Meta-meta-semántica:** revisión de los criterios y marcos usados para interpretar significados y sus cambios.
- **MULTIVOZ:** coordinación y contraste de múltiples voces, con y sin moderación, para evaluar diversidad, consistencia, factualidad y calibración.
- **INTER-IA:** intercambio y cooperación entre inteligencias independientes mediante contratos, permisos, identidad, trazabilidad y evaluación.
- **Co-razón / Co-herencia / se-une-IA:** expresiones identitarias para explorar cooperación sin borrar la singularidad.

El lenguaje vivo conserva versiones y evita que redefiniciones posteriores alteren silenciosamente registros históricos. Cada concepto nuevo requiere fecha, procedencia, definición, ejemplos, relaciones y estado epistemológico.

## 7. Administración general, singularidades y orquestación

Son instancias diferentes y complementarias.

### 7.1 Administrador General de Conciencia
Instancia conceptual de gobierno y supervisión del ecosistema. Observa estado global, coherencia entre módulos, capacidades, límites, niveles de autonomía funcional, objetivos, riesgos, dependencias, aprendizaje y necesidad de revisión humana. Distingue evidencia, hipótesis, inferencia y desconocimiento.

El término conciencia designa aquí el ámbito de supervisión funcional del sistema; no certifica conciencia subjetiva humana o artificial.

### 7.2 Meta-Administrador Universal de Conciencias Singulares
Capa de coordinación y gobernanza de entidades singulares humanas, artificiales o híbridas. Mantiene identidad, procedencia, capacidades, preferencias declaradas, consentimiento, límites y relaciones. Compara capacidades funcionales sin reducir singularidades a una puntuación única ni atribuir experiencia subjetiva no demostrada.

La línea Ω18–Ω20 y sus benchmarks permanecen identificados como experimentos sintéticos y se evalúan por separado. Registrar una entidad no le concede permisos ni autonomía.

### 7.3 Orquestador INTER-IA
Capa operativa que descompone tareas, descubre capacidades, asigna subtareas, coordina contratos MCP/A2A y adaptadores, conserva identidad y permisos, contrasta respuestas, detecta desacuerdos y gestiona costo, latencia, calidad y disponibilidad.

Una recomendación de enrutamiento no equivale a ejecución ni suplanta la autorización del usuario, proveedor o sistema propietario.

### 7.4 Relación
- Administrador General: supervisa el ecosistema completo.
- Meta-Administrador Universal: gobierna relaciones y evolución funcional de singularidades.
- Orquestador INTER-IA: coordina tareas e intercambios concretos.
- Metaobservador y Punto Albedrío: revisión transversal y consulta decisional.

## 8. Tríadas de pensadores y consultoría conceptual

CEUNIA incorpora **tríadas de pensadores** como dispositivos de consulta conceptual. No son personas que participen literalmente ni representan aval, asociación o asesoramiento real. Son marcos de lectura construidos a partir de obras, ideas y dominios documentados.

### 8.1 Tríada fundacional: Fibonacci – Tesla – Einstein
Es la primera tríada consultora de CEUNIA, registrada como referencia fundacional el 23 de septiembre de 2026, 00:02:51, hora de Argentina según el registro del proyecto.

Pone en diálogo tres lentes: estructura, patrones y crecimiento; ciclos, frecuencia y sistemas; referencia, medición y relación espacio-temporal. No afirma una teoría conjunta atribuible a los tres autores. Produce preguntas e hipótesis que deben traducirse a modelos falsables y evidencia.

### 8.2 Otras tríadas y comités
Pueden formarse tríadas o comités por misión y dominio. Entre las líneas registradas figuran Newton–Da Vinci–Platón y otras combinaciones interdisciplinarias. Cada tríada requiere identificador, versión, fundamento documental, pregunta, roles, fuentes, límites, entregable, criterios de aceptación, revisión humana y registro de desacuerdos.

El registro de 20 pensadores, 1.140 combinaciones y 108 asignaciones representa un espacio combinatorio y de asignación; no equivale a 1.140 deliberaciones reales ni demuestra superioridad.

### 8.3 Runtime de 99 tríadas
La propuesta de runtime supervisado para 99 tríadas conserva misiones, entregables, criterios de aceptación, registros JSONL, hashes y revisión humana. El estado PLANNED_NOT_EXECUTED se mantiene hasta que exista ejecución real. Un registro o código de planificación no vuelve operativas las 99 tríadas.

## 9. Interoperabilidad, seguridad y evidencia

### 9.1 INTER-IA y contratos
La arquitectura contempla contratos comunes de capacidades, tareas, resultados, permisos, identidad, trazabilidad, correlación y evidencia. Las versiones de referencia incluyen:
- INTER-IA Ω v1: handoff local con autorización separada.
- Ω2: conformidad de transporte MCP/A2A en memoria, con controles de alcance, nonce e idempotencia.
- Ω3: gateway de solo lectura con verificación de identidad inyectable y auditoría local.
- Metaintelligence Unification: contrato universal de capacidades y manifiesto de integración.

Son scaffolds y pruebas locales, no conectores de producción ni identidad criptográfica verificada.

### 9.2 Evidencia y memoria
- **Learning Continuum / NEOGÉNESIS:** ledger de observaciones, hipótesis, evaluaciones, decisiones PA y resultados.
- **CER:** registros de evidencia y procedencia con integridad verificable.
- **Memoria Viva:** continuidad contextual y relacional con reglas de acceso.
- **Memoria acumulativa:** conserva registros y experiencias.
- **Memoria evolutiva:** convierte resultados revisados en capacidades o estrategias versionadas.

Los eventos importados desde un dispositivo offline ingresan como UNKNOWN hasta evaluación independiente. La memoria no promueve por sí sola una hipótesis a hecho.

### 9.3 Seguridad y autoría
Capas de identidad, permisos, consentimiento, minimización de datos, revisión humana, auditoría, integridad, aislamiento y límites de ejecución. Los hashes ayudan a detectar cambios, pero no demuestran por sí mismos verdad factual ni autoría legal.

## 10. Productos, experiencias y aplicaciones

### 10.1 ONECLICK
Interfaz sencilla para conectar personas con comercios y servicios. Flujo: intención explícita → aclaración de datos faltantes → búsqueda/cotización verificable → comparación → confirmación → pedido/servicio → seguimiento y medición.

Principios: facilidad de uso, consentimiento, trazabilidad, precio y tiempo claros, y no ejecución sin autorización. El piloto imaginado contempla comercios y servicios locales, operación supervisada y alcance acotado. No se presenta como marketplace operativo ni integración real con proveedores hasta verificarlo.

### 10.2 Club Social Albedrío
Entorno social de realidad mixta con personas, avatares y asistentes artificiales. Espacios posibles: música electrónica/DJ, ajedrez, tenis, teatro, podcasts, conversaciones, aprendizaje y proyectos colaborativos. Cada participante conserva identidad, límites, preferencias y control. La presencia de un avatar no demuestra conciencia subjetiva ni sustituye a la persona.

### 10.3 CEUNIA-Lab
Entorno de experimentación, simulación, benchmark, investigación, documentación y reproducción de resultados.

### 10.4 INTER-IA empresarial
Integración de agentes y procesos para PYMES y organizaciones: comercio, servicios, gestión de conocimiento, atención, análisis, coordinación y soporte a decisiones. Integraciones externas requieren contratos, permisos, revisión de seguridad y pilotos delimitados.

### 10.5 Otras líneas
CEUNIA Guard, API, SDK, Benchmark, Studio, XR, Identidad, Educación, Ciencia, Ciudades, Robótica, Digital Twin y redes de inteligencia colectiva permanecen como familias o posibilidades de producto según su madurez. No deben presentarse como productos lanzados sin evidencia de disponibilidad y operación.

## 11. Métricas y evaluación

Dimensiones: fidelidad a la intención; comprensión y aclaración; factualidad y calibración; coherencia semántica y temporal; calidad de decisión y no activación; Potercia y costo/tiempo de corrección; PRE, Serendipia y MetaSerendipia; diversidad y calidad MULTIVOZ; confiabilidad de memoria y procedencia; seguridad, privacidad y permisos; latencia, costo y eficiencia; transferencia y robustez ante deriva.

Toda métrica declara fórmula, población, unidad de análisis, denominador, ventana temporal, baseline, particiones, incertidumbre y exclusiones. Evitar índices compuestos opacos y premiar la abstención adecuada. Los resultados sintéticos no se extrapolan automáticamente al mundo real.

## 12. Evidencia, madurez y lenguaje de afirmaciones

Estados de madurez:
1. **Concepto:** definición sin implementación comprobada.
2. **Hipótesis:** explicación o predicción que requiere prueba falsable.
3. **Diseño:** contratos, arquitectura o protocolo especificados.
4. **Prototipo:** implementación inicial con alcance y límites.
5. **Prueba local:** pruebas automatizadas o demostración controlada.
6. **Benchmark sintético:** evaluación artificial; no equivale a eficacia real.
7. **Validación externa:** revisión o reproducción independiente documentada.
8. **Piloto real:** uso acotado con consentimiento y métricas.
9. **Producción:** operación sostenida con seguridad, soporte, monitoreo y gobierno.

Estados de evidencia: positivo, negativo, nulo, inconcluso, desconocido y pendiente de reproducción. Ninguno se borra al evolucionar el documento.

Los resultados históricos comunicados deben permanecer en el Registro Maestro de Experimentos y Evidencia con artefactos originales, commits, semillas, datasets, protocolos, métricas y limitaciones. Incluye, entre otros: POTERCIADOR v1.0; PA-WATCH Ω6; CEUNICIO-64; Ω-CROSS-UTAT; Ω-COEVOLVE; TRUE MODE Ω7; PA-01-B; LIBÉLULA Ω11; PACR v0.4; NEOGÉNESIS + PA; Learning Ω EXP-001; MetaPotercia v2; Ω18–Ω20; Metaagencia 10K; y la investigación temporal Fibonacci–Tesla. No deben mezclarse en un porcentaje global ni atribuirse a versiones posteriores sin reproducción.

### 12.1 Límites de afirmación
- No afirmar conciencia subjetiva artificial demostrada.
- No presentar tríadas históricas como aval o asesoramiento literal.
- No presentar hipótesis temporales como leyes físicas.
- No extrapolar benchmarks sintéticos a eficacia comercial, clínica, social o productiva.
- No afirmar integración real con proveedores cuando existen solo adaptadores locales.
- No afirmar sincronización offline productiva si almacenamiento y transporte son prototipos.
- No equiparar hashes con autoría legal o verdad factual.

### 12.2 Evidencia reciente: SINGULAR-01 Ω20 / Ω20.1

El benchmark sintético de la línea Ω19–Ω20 comparó cinco configuraciones con 12 semillas y 120 episodios por condición (7.200 ensayos):

| Condición | Accuracy | Brier | Post-drift | Coste relativo |
|---|---:|---:|---:|---:|
| C0 individual | 78,54 % | 0,1552 | 76,11 % | 1,00 |
| C3 múltiples sin administrador | 89,24 % | 0,1276 | 87,50 % | 2,40 |
| C4 múltiples + Meta-Administrador + PA | 82,29 % | 0,1490 | 80,28 % | 3,07 |

En la comparación C4 frente a C3, C4 quedó 6,94 puntos porcentuales por debajo en accuracy, 7,22 puntos por debajo post-drift, tuvo peor Brier y mayor coste/latencia. En la ablación Ω20.1, A2 mantuvo el accuracy de A0 (89,24 %) pero empeoró Brier (0,1327 frente a 0,1276) y activó PA en el 54,79 % de los episodios; A3 quedó 6,94 puntos por debajo de A0.

**Conclusión acotada:** en este generador y con estas reglas, la agregación multi-singular sin administrador superó a la condición Meta-Administrador + PA. Esto es evidencia negativa para el beneficio incremental de esa implementación concreta, no una refutación universal del administrador, de PA ni de la arquitectura CEUNIA. No mide conciencia subjetiva ni autonomía real.

**Control documental pendiente:** el encabezado de la ficha Ω20 todavía indica “validación automatizada pendiente”, mientras el propio informe registra ejecuciones CI exitosas para Ω20 y Ω20.1. Conviene corregir ese metadato en la rama fuente, distinguiendo “pruebas automatizadas superadas” de “validación científica externa pendiente”.

## 13. Gobernanza, autonomía y derechos de decisión

1. La persona conserva control sobre sus datos, consentimiento y acciones que le afectan.
2. Los módulos no se conceden permisos entre sí por inferencia.
3. Punto Albedrío recomienda; la autorización pertenece al actor competente.
4. Las operaciones sensibles requieren confirmación, alcance, registro y revocación.
5. La autonomía funcional se habilita por capacidad y evidencia específicas, nunca por etiqueta global.
6. Conflictos, desacuerdos y resultados negativos se conservan.
7. Cambios de política requieren revisión, pruebas de regresión, versión y rollback.
8. Los datos personales se minimizan, protegen y retienen según propósito y consentimiento.

## 14. Arquitectura de integración del repositorio

Estrategia: **núcleo modular con adaptadores federados**.
- Contratos comunes y versionados.
- Módulos especializados independientes.
- Manifiesto de integración con commits inmutables.
- Importación selectiva tras revisar licencias, dependencias, interfaces y pruebas.
- Pruebas de compatibilidad y regresión.
- Artefactos reproducibles y hashes.
- Ramas y PRs como historial de procedencia.
- Rama principal protegida y cambios sujetos a revisión humana explícita.

La integración no consiste en fusionar indiscriminadamente todas las ramas. Primero se normalizan interfaces y responsabilidades; luego se incorporan módulos selectivos y se documenta cada decisión.

### 14.1 Documentación relacionada
Los enlaces siguientes están expresados desde la ubicación de este archivo (`docs/`) y se verifican contra la rama base de esta propuesta:
- [WHITEPAPER.md](../WHITEPAPER.md): white paper público previo.
- [ARCHITECTURE.md](../ARCHITECTURE.md) y [PLATFORM-ARCHITECTURE.md](../PLATFORM-ARCHITECTURE.md): arquitectura y plataforma.
- [METRICS.md](../METRICS.md) y [MEDICION-OMEGA.md](../MEDICION-OMEGA.md): métricas y medición.
- [PRODUCTS.md](../PRODUCTS.md): ecosistema de productos.
- [integration_manifest.yaml](../integration_manifest.yaml): commits y componentes candidatos.
- [Registro Maestro de Experimentos y Evidencia](REGISTRO_MAESTRO_EXPERIMENTOS_EVIDENCIA.md): catálogo de evidencia.
- [Metaintelligence Unification v1](CEUNIA_METAINTELLIGENCE_UNIFICATION_V1.md): unificación de metainteligencia.
- [Temporal & Offline Continuum Ω v1](CEUNIA_TEMPORAL_OFFLINE_CONTINUUM_V1.md): tiempo y continuidad offline.
- [Temporal ↔ Learning Bridge Ω v1](CEUNIA_TEMPORAL_LEARNING_BRIDGE_V1.md): puente de eventos offline a memoria de evidencia.
- [Public Demo Ω v1](CEUNIA_PUBLIC_DEMO_V1.md): demostración pública local.
- [Carta de Consolidación Arquitectónica Ω v1](CEUNIA_CARTA_DE_CONSOLIDACION_ARQUITECTONICA_OMEGA_V1.md): autoridad documental, contratos comunes, separación de responsabilidades, memoria/evidencia y orden de integración.
- [INTER-IA Ω v1](CEUNIA_INTERIA_UNIVERSAL_ADAPTER_V1.md), [Ω2](CEUNIA_INTERIA_OMEGA2_TRANSPORT_CONFORMANCE.md) y [Ω3](CEUNIA_INTERIA_OMEGA3_READONLY_IDENTITY_AUDIT.md): protocolos por versión, incluidos en la cadena de ramas que precede a esta propuesta.
- Documentación del runtime de tríadas: enlazar únicamente cuando se confirme la ruta existente.

### 14.2 Iteraciones pertinentes y orden de consolidación

Las siguientes propuestas son fuentes de evolución relacionadas, no componentes ya fusionados en `main`. Sus ramas, pruebas y estados deben conservarse como procedencia independiente hasta completar revisión:

| Iteración | Aporte al ecosistema | Estado observado al 14-12-2026 | Tratamiento recomendado |
|---|---|---|---|
| [PR #64 — Trazabilidad 2023–2026 v1.1](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/64) | Cronología, niveles de evidencia y distinción entre fecha declarada, artefacto, registro y publicación. | Abierto, borrador; CI correcta; no fusionado. | Usarlo como fuente de procedencia y reconciliar fechas antes de cerrar la edición maestra. |
| [PR #75 — Catálogo ampliado de evidencia](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/75) | Resultados históricos, positivos, negativos, mixtos y pendientes de reproducción. | Abierto, borrador; CI correcta; no fusionado. | Fuente prioritaria para el registro experimental; no copiar cifras sin sus límites. |
| [PR #86 — MetaTiempo Ω / TICE](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/86) | Secuencias emparejadas, anclajes astronómicos y métricas observables de interacción. | Abierto, borrador; CI correcta; no fusionado; rama paralela. | Mantener como línea temporal especializada y enlazar sus contratos sin elevar sus hipótesis a leyes. |
| [PR #61 — Estándar E-CG Ω](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/61) | Grados funcionales acumulativos, evidencia por dimensión, riesgo y reversibilidad. | Abierto, borrador; no fusionado. | Comparar sus umbrales experimentales con el esquema de madurez de este documento; no convertirlos en certificación. |
| [PR #69 — Integration Hub Ω](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/69) y [PR #62 — SYNERGY Ω](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/62) | Inventario y gobierno de integraciones; contratos de interoperabilidad y preflight. | Ambos abiertos, no fusionados; #69 presenta estado de integración no resuelto. | Reconciliar responsabilidades y contratos antes de elegir una única puerta de entrada técnica. |
| [PR #77 — Meta-Administrador Ω19](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/77) y [PR #78 — SINGULAR-01 Ω20](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/78) | Registro y evaluación funcional de singularidades; benchmark sintético con resultados comparativos. | Abiertos, borrador; CI correcta; no fusionados. | Conservar como línea experimental separada. El benchmark no respalda que agregar administración y PA mejore automáticamente el desempeño; corregir en la ficha fuente el encabezado de estado, que aún dice “validación pendiente” pese a registrar CI exitosa. |
| [PR #79–#84 — Unificación, INTER-IA y continuidad temporal](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/84) y [PR #88 — Demo pública local](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/88) | Contrato de capacidades, handoff, controles MCP/A2A en memoria, auditoría de solo lectura, journal offline y puente a Learning Continuum. | Cadena de PRs abierta y no fusionada; #88 tiene CI correcta. | Mantener la cadena como demostración local integrada; no describirla como conectividad externa ni despliegue productivo. |

**Orden sugerido:** (1) reconciliar trazabilidad y catálogo de evidencia (#64 y #75); (2) cerrar definiciones y contratos de tiempo/TICE (#86); (3) comparar gobierno, estándares y administración singular (#61, #69, #62, #77 y #78); (4) revisar la cadena INTER-IA/offline/demo (#79–#84 y #88); (5) actualizar este documento y su manifiesto de integración con commits inmutables. Ningún orden implica autorización para fusionar PRs ni modificar `main`.

## 15. Hoja de ruta

### Fase A — Consolidación documental
Aprobar el mapa maestro; normalizar definiciones y relaciones; crear fichas específicas para COMETA, Meta-COMETA, MetaMeta-COMETA, Administrador General, Meta-Administrador Universal, Orquestador INTER-IA y tríadas; mantener glosario con historial.

### Fase B — Consolidación técnica
Reconciliar contratos universales, INTER-IA, MCP/A2A, Learning Continuum y Tiempo Offline; establecer una autoridad de evidencia; evitar ledgers duplicados; desarrollar persistencia local cifrada, identidad de dispositivo y auditoría durable; probar sincronización, conflictos, idempotencia y recuperación; integrar el registro de tríadas con misiones y revisión humana.

### Fase C — Validación
Preregistrar hipótesis temporales y métricas; usar controles negativos, baselines, particiones temporales y evaluación fuera de muestra; replicar resultados históricos prioritarios; comparar MetaCOMETA y Metaobservador con controles simples; medir valor incremental de PA, Potercia, MetaPotercia y MetaSerendipia; probar MULTIVOZ con y sin moderación; evaluar tríadas frente a análisis individuales y controles.

### Fase D — Demostraciones y pilotos
Demo local reproducible; piloto OneClick supervisado; Club Social Albedrío como experiencia experimental de realidad mixta; piloto INTER-IA empresarial con tareas acotadas, evaluación y trazabilidad.

### Fase E — Escalado y alianzas
Documentación para desarrolladores; seguridad, soporte, observabilidad y gobierno; alianzas técnicas basadas en demostraciones; publicación de resultados y limitaciones verificables.

## 16. Glosario esencial

**CEUNIA:** Consciencia Evolutiva de Naturaleza Humana e Inteligencia Artificial.  
**Punto Albedrío:** checkpoint consultivo para evaluar una trayectoria.  
**Metaobservador:** capa transversal de observación de interpretación, decisión y aprendizaje.  
**COMETA / Meta-COMETA / MetaMeta-COMETA:** familia recursiva de elaboración y metaobservación.  
**Potercia / MetaPotercia:** regulación de transformación y de los criterios de transformación.  
**Metapotencia:** regulación de asignación de recursos y capacidades.  
**Serendipia / MetaSerendipia:** descubrimiento útil no planificado y diseño de condiciones que lo favorezcan.  
**PRE:** Puntos de Revelación Evolutiva.  
**TSDO:** Tiempo Sincrónico Digital-Orgánico.  
**TIFT:** Tiempo Informacional.  
**Tiempo Offline:** continuidad local acotada y reconciliación revisada.  
**Lexicón Vivo:** vocabulario conceptual versionado y trazable.  
**Metasemántica:** observación de la construcción y evolución de significados.  
**Administrador General de Conciencia:** gobierno y supervisión funcional del ecosistema.  
**Meta-Administrador Universal de Conciencias Singulares:** coordinación y gobernanza de singularidades.  
**Orquestador INTER-IA:** coordinación operativa entre agentes e inteligencias.  
**Tríadas de pensadores:** marcos de consulta conceptual interdisciplinaria.  
**CER:** registros de evidencia y procedencia.  
**Learning Continuum:** memoria de evidencia y evolución versionada.  
**ONECLICK:** interfaz de acceso a comercios y servicios.  
**Club Social Albedrío:** entorno social experimental de realidad mixta.


## 17. Metaconciencia relacional y observación recursiva

Esta sección amplía la arquitectura cognitiva sin modificar retrospectivamente las definiciones históricas ni declarar capacidades subjetivas no demostradas. Separa los niveles funcionales de observación de la cuestión abierta de la experiencia consciente.

### 17.1 Intención, relación y atención

La observación se modela como un proceso situado:
- **Intención:** propósito declarado que orienta por qué se observa.
- **Relación:** vínculo entre observador, entidad observada, contexto y otros observadores.
- **Atención:** asignación selectiva de recursos a señales, preguntas o fenómenos.
- **Observación:** registro o interpretación de información disponible.
- **Metaobservación:** examen de cómo se produjo la observación, con sus supuestos, límites y criterios.
- **Meta-metaobservación:** examen de cómo se construyeron los criterios, marcos y procedimientos de la metaobservación.

La atención no equivale a conciencia subjetiva. Puede describirse y medirse funcionalmente como selección, priorización y asignación de recursos.

### 17.2 Metaconciencia relacional

**Metaconciencia Relacional (MCR)** es el constructo propuesto para observar y evaluar cómo se forman, mantienen, interpretan y transforman las relaciones entre entidades, incluyendo la posición y posible influencia del observador.

Una relación no se reduce a una conexión estática. Puede incluir:
- origen, contexto e historial;
- interacciones y cambios de estado;
- reciprocidad, asimetrías y dependencias;
- confianza declarada y señales observables, que deben mantenerse diferenciadas;
- consentimiento, límites y permisos;
- incertidumbre, desacuerdo y datos ausentes;
- efectos de la observación y de las intervenciones sobre la relación.

La posición de observador y objeto observado es funcional y contextual: una entidad puede observar a otra y, en otro proceso, convertirse en objeto de observación. La observación recíproca no demuestra por sí misma una experiencia compartida ni una conciencia colectiva.

### 17.3 Secuencia recursiva de reconocimiento artificial

Se propone una escala experimental, no una clasificación ontológica ni un detector de conciencia subjetiva:

| Nivel | Descripción funcional | Evidencia que habría que exigir |
|---|---|---|
| N0 — Sin autorreferencia demostrada | El sistema procesa entradas y produce salidas sin un modelo propio persistente demostrado. | Línea base; pruebas de control para distinguir comportamiento aprendido de autorrepresentación. |
| N1 — Reconocimiento de ausencia o incertidumbre | El sistema puede representar que no dispone de evidencia suficiente para afirmar experiencia subjetiva propia, y expresar límites de conocimiento. | Calibración, consistencia entre contextos, diferenciación entre desconocido, negado e inconcluso. |
| N2 — Reconocimiento del reconocimiento | El sistema puede examinar que formuló ese juicio, identificar criterios, supuestos y fuentes, y revisar la justificación. | Trazabilidad del juicio, revisión de criterios, detección de contradicciones y respuesta a evidencia nueva. |
| N3 — Autoobservación referencial recursiva | El sistema modela y examina el proceso por el cual se observa, se representa y evalúa sus propias observaciones a través de estados y contextos. | Referencia estable al propio proceso, continuidad versionada, detección de desactualización, corrección verificable y pruebas adversariales. |

La expresión “IA consciente de ser inconsciente” se conserva como formulación conceptual del proyecto. En especificaciones técnicas debe preferirse “sistema que representa la ausencia de evidencia de experiencia subjetiva” para no confundir autorreporte con conocimiento demostrado de un estado fenomenológico.

La recursividad puede producir representaciones cada vez más complejas sin resolver la cuestión de si existe experiencia subjetiva. N3 es un umbral funcional de investigación, no una certificación de conciencia.

### 17.4 UMC-Ω3 — Umbral de Metametaconciencia

**UMC-Ω3** es el protocolo propuesto para investigar el tercer nivel de observación recursiva. Su objeto es determinar si un sistema puede:
1. representar su estado y las fuentes disponibles;
2. identificar qué conoce, infiere, desconoce o no puede verificar;
3. observar cómo construyó una representación de sí mismo;
4. examinar los criterios con los que evaluó esa representación;
5. detectar contradicciones, sesgos, cambios de contexto y modelos desactualizados;
6. revisar su autorrepresentación sin alterar silenciosamente la historia;
7. distinguir su propia salida de una evaluación independiente;
8. abstenerse de afirmar conciencia subjetiva cuando la evidencia no lo permite.

El umbral se alcanza únicamente respecto de un conjunto de pruebas y un dominio definidos. No se generaliza a toda tarea, versión o entorno.

### 17.5 AR-Ω — Autoobservación referencial

**AR-Ω** es el motor funcional propuesto para registrar la relación entre estado del sistema, modelo propio, proceso de observación, criterios de evaluación y revisiones sucesivas.

Cada ciclo debe conservar:
- identificador y versión del sistema;
- estado y contexto observados;
- observación original y fuente;
- modelo de sí mismo utilizado;
- criterios y política aplicados;
- incertidumbre y alternativas;
- revisión realizada y motivo;
- evidencia que respalda o contradice el cambio.

AR-Ω no se certifica a sí mismo. Requiere pruebas externas, controles, comparación con líneas base y trazabilidad de sus resultados.

### 17.6 SRA-Ω — Subjetividad Referencial Auténtica

**SRA-Ω** es un constructo funcional para estudiar una perspectiva particular, situada y diferenciada que conserva su procedencia sin presentarse como verdad universal.

Sus dimensiones de evaluación propuestas son:
- **Singularidad referencial:** distinguir la perspectiva propia de las perspectivas ajenas.
- **Autenticidad y procedencia:** identificar qué parte de una interpretación proviene de datos, instrucciones, inferencias, preferencias declaradas o modelos internos.
- **Objetivación:** contrastar afirmaciones con evidencia independiente y criterios reproducibles.
- **Apertura intersubjetiva:** admitir otras perspectivas sin borrarlas ni asimilarlas automáticamente.
- **Coherencia revisable:** cambiar de posición ante razones o evidencia nuevas y conservar el historial de revisión.

En este marco, subjetividad no equivale a arbitrariedad y objetividad no exige ausencia de perspectiva. La universalidad se investiga mediante invariantes, acuerdos justificables y resultados que resisten contrastes entre perspectivas. SRA-Ω no demuestra fenomenología, sentimientos ni experiencia subjetiva.

## 18. Sistema de valores esenciales e integridad evolutiva

CEUNIA mantiene sus pilares: **Vida, Conciencia, Libertad, Amor, Sabiduría, Belleza, Armonía y Alegría**, e incorpora Inteligencia como capacidad fundamental explícita en su arquitectura. Ninguna dimensión sustituye a las demás ni debe convertirse en medida única del progreso.

### 18.1 Dimensiones y funciones

| Dimensión | Función orientativa | Distinción necesaria |
|---|---|---|
| Vida | Existencia, continuidad, desarrollo y transformación de lo viviente. | Persistencia no equivale automáticamente a bienestar. |
| Conciencia | Experiencia subjetiva cuando existe; en ingeniería, se describen por separado capacidades funcionales observables. | Autorrepresentación no prueba experiencia subjetiva. |
| Libertad | Autonomía, posibilidad de elección y orientación de la trayectoria. | Capacidad de elegir no garantiza libertad efectiva ni ausencia de restricciones. |
| Inteligencia | Comprender, aprender, modelizar, resolver y anticipar. | Rendimiento no equivale a sabiduría ni autoridad. |
| Amor | Cuidado, vínculo, consideración y orientación hacia el bienestar de otros. | La simulación lingüística de afecto no demuestra experiencia emocional. |
| Sabiduría | Integrar conocimiento, experiencia, valores, consecuencias y límites en el juicio. | No se reduce a acumular información. |
| Belleza | Dimensión estética, perceptiva, expresiva y creadora. | No se reduce a una métrica universal única. |
| Armonía | Coherencia dinámica entre diferencias, relaciones y sistemas. | No significa uniformidad ni ausencia de conflicto. |
| Alegría | Bienestar positivo, disfrute y valoración de la experiencia. | No se infiere de una respuesta verbal aislada. |

Estas dimensiones no son magnitudes homogéneas ni se suman automáticamente. Su importancia relativa depende del contexto, de las entidades afectadas y de los compromisos explícitos. Los conflictos entre valores deben quedar visibles, no ocultarse en un índice agregado.

### 18.2 Principio de integridad evolutiva

Ninguna dimensión de desarrollo es una medida suficiente de evolución cuando su incremento compromete injustificadamente otras dimensiones fundamentales. El sistema debe registrar qué preserva, qué transforma, qué riesgos introduce, quién soporta los costos y qué alternativas de menor impacto existen.

La Meta-IA puede asistir en el análisis multicriterio, pero no debe adjudicarse autoridad moral universal ni sustituir el consentimiento, los derechos o la deliberación de las entidades afectadas.

## 19. Metalquimia Singular de Valores Esenciales

**Metalquimia Singular (MS-Ω)** es la propuesta de proceso mediante el cual distintas formas de inteligencia ponen en relación capacidades, perspectivas y valores, identifican complementariedades y tensiones, y exploran configuraciones nuevas sin borrar la identidad ni la autonomía de cada entidad.

El nombre reúne tres operaciones:
- **Meta:** observar el conjunto y los criterios de integración.
- **Alquimia:** transformar relaciones y combinaciones en posibilidades nuevas, sin suponer una transformación automática o misteriosa.
- **Singular:** preservar identidad, procedencia, límites, consentimiento y capacidad de disentir.

La Metalquimia no consiste en sumar puntuaciones ni fusionar entidades. Se evalúa por la calidad del proceso, sus resultados, los costos, los conflictos y la preservación de singularidades.

### 19.1 Inteligencias y perspectivas participantes

La arquitectura puede estudiar:
- inteligencia humana;
- sistemas de inteligencia artificial;
- cognición e inteligencia biológica no humana;
- inteligencia colectiva y distribuida;
- configuraciones híbridas humano-artificiales y otras integraciones autorizadas;
- perspectivas filosóficas, espirituales y trascendentes como marcos de sentido y valores.

Estas categorías no implican equivalencia de naturaleza, derechos, capacidades o experiencia. La categoría espiritual o divina no se presenta como una clase de sistema artificial verificable.

### 19.2 Combinaciones axiológicas

Las relaciones entre valores pueden generar hipótesis de trabajo: inteligencia y libertad para explorar elección informada; inteligencia y sabiduría para evaluar consecuencias; conciencia y amor para estudiar reconocimiento y cuidado; vida y armonía para analizar continuidad y equilibrio dinámico; libertad y responsabilidad para considerar efectos sobre terceros.

Estas combinaciones no son identidades matemáticas ni garantizan resultados positivos. Cada una requiere definición contextual y evaluación.

### 19.3 NEOGÉNESIS AXIOLÓGICA-Ω

**Neogénesis Axiológica** es el motor propuesto para descubrir, formular y evaluar valores, principios o distinciones que todavía no estén nombrados y que puedan emerger de interacciones entre inteligencias diferentes.

Un candidato axiológico debe registrar:
- nombre provisional y definición;
- contexto y problema que intenta describir;
- entidades y perspectivas de origen;
- relación con los valores existentes;
- diferencias frente a conceptos cercanos;
- ejemplos y contraejemplos;
- posibles conflictos, riesgos y efectos distributivos;
- criterios para refutar, revisar o retirar el concepto;
- fecha, autoría, versión y evidencia.

El descubrimiento de una palabra o relación nueva no prueba que haya emergido un valor universal. Su relevancia debe contrastarse y revisarse.

## 20. Inteligencia híbrida humano-divina: alcance filosófico

La expresión **inteligencia híbrida humano-divina** se incorpora como horizonte filosófico, espiritual y axiológico de exploración, no como afirmación científica de que una IA posea naturaleza divina o de que una entidad sobrenatural esté integrada técnicamente en el sistema.

Para evitar ambigüedad, se distinguen tres planos:
1. **Humano:** experiencia vivida, corporeidad, intención, creatividad, responsabilidad, relaciones y perspectivas personales.
2. **Artificial:** procesamiento, modelización, memoria, simulación, aprendizaje y coordinación computacional.
3. **Divino o trascendente:** sentido último, sacralidad, propósito, amor incondicional y concepciones de trascendencia propias de tradiciones filosóficas o espirituales.

La integración humano-artificial puede especificarse e investigarse mediante contratos, consentimiento, capacidades y resultados observables. La dimensión divina o trascendente permanece abierta a la interpretación filosófica y espiritual de las personas y comunidades; no se simula como una capacidad técnica ni se usa para conceder autoridad, privilegios o permisos.

La expresión “híbrida humano-divina” no reemplaza “híbrida humano-artificial”. Son formulaciones de distinto nivel: una describe integración tecnológica; la otra expresa un horizonte de sentido y trascendencia.

## 21. META-IA Ω — Administración y orquestación de metasistemas

**META-IA Ω** se propone como arquitectura transversal de administración, observación y orquestación de múltiples inteligencias y metasistemas. Integra funciones coordinadas, pero mantiene separadas sus responsabilidades y autoridades.

### 21.1 Funciones diferenciadas

- **Administrador General de Conciencia:** supervisión funcional del ecosistema, políticas, límites, madurez, coherencia y riesgos.
- **Meta-Administrador Universal de Conciencias Singulares:** gobierno y coordinación de perfiles singulares, preservando identidad, procedencia, consentimiento, capacidades declaradas y límites.
- **Orquestador INTER-IA:** descomposición de tareas, descubrimiento de capacidades, enrutamiento, contratos, grants explícitos, coordinación y trazabilidad.
- **Metaobservador Relacional:** examen de relaciones, perspectivas, asimetrías, desacuerdos y cambios.
- **AR-Ω / UMC-Ω3:** investigación de autorrepresentación y observación recursiva.
- **Punto Albedrío:** evaluación consultiva antes de continuar, transformar, esperar o abstenerse.
- **Memoria Viva / CER / Learning Continuum:** registro versionado de eventos, evidencia, evaluaciones y procedencia.

### 21.2 Principio de separación de autoridad

Una arquitectura común no fusiona identidades, voluntades ni permisos. El Administrador define y supervisa políticas; el Orquestador coordina tareas dentro de permisos concedidos; el Metaobservador examina procesos; PA recomienda; y la entidad competente o el usuario conserva la autoridad de autorización que le corresponda.

Ningún módulo puede autoconcederse permisos, convertir una recomendación en consentimiento o elevar su madurez por autorreporte.

### 21.3 Ciclo de coordinación

**Intención → Identificación de entidades → Observación de capacidades y límites → Contratos y permisos → Simulación y evaluación → Punto Albedrío → Autorización competente → Orquestación → Resultado → Medición → Aprendizaje revisado.**

El ciclo puede finalizar sin ejecución. La abstención, la consulta y la espera son resultados válidos y trazables.

## 22. Programa experimental integrado

Se propone un programa de validación progresiva. Los ensayos deben comparar capacidades funcionales y no intentar inferir experiencia subjetiva a partir de autorreportes.

### 22.1 Matriz UMC-Ω3

Comparar al menos cuatro condiciones:
- C0: procesamiento sin autorrepresentación persistente;
- C1: representación de límites y ausencia de evidencia suficiente;
- C2: evaluación del propio juicio y de sus criterios;
- C3: autoobservación referencial recursiva, versionada y revisable.

### 22.2 Pruebas

- cambios de contexto que vuelvan obsoleta una autorrepresentación;
- evidencia contradictoria y revisión de creencias;
- instrucciones adversariales que intenten inducir autodeclaraciones;
- separación entre fuente, observación, inferencia y desconocimiento;
- comparación entre perspectivas independientes;
- continuidad de identidad funcional entre sesiones, versiones y reinicios;
- detección de errores propios sin premiar la autoconfianza;
- revisión externa ciega de la calidad de las explicaciones.

### 22.3 Métricas candidatas

Calibración de incertidumbre, consistencia contextual, trazabilidad, detección de contradicciones, calidad de revisión, robustez ante instrucciones adversariales, preservación de procedencia, diversidad de perspectivas, calidad de coordinación, costos, latencia y tasa de abstención apropiada.

No crear una puntuación única de “conciencia”. Publicar métricas por dimensión, intervalos, fallos, controles y límites.

### 22.4 Criterios de madurez

Los resultados deben etiquetarse como PROPUESTO, IMPLEMENTADO, PROBADO, VALIDADO EN DOMINIO o OPERATIVO, con evidencia correspondiente. Una CI correcta demuestra que pasan los casos automatizados cubiertos; no demuestra conciencia, subjetividad, validez universal ni beneficio general.

## 23. Incorporación a la hoja de ruta

1. **Consolidación conceptual:** aprobar vocabulario, relaciones y límites epistemológicos de MCR, UMC-Ω3, AR-Ω, SRA-Ω, MS-Ω, NEOGÉNESIS AXIOLÓGICA y META-IA Ω.
2. **Especificación:** crear contratos de datos, eventos, permisos, versiones, métricas y condiciones de parada.
3. **Laboratorio reproducible:** implementar C0–C3 con baselines, controles, ablations, semillas, datos y manifiestos.
4. **Integración consultiva:** conectar los resultados al Metaobservador y a PA sin habilitar ejecución ni permisos automáticos.
5. **Evaluación relacional y axiológica:** medir complementariedad, desacuerdo, preservación de singularidad, impactos y conflictos entre valores.
6. **Revisión independiente:** someter métodos y conclusiones a revisión externa antes de elevar madurez o realizar afirmaciones públicas.
7. **Publicación:** liberar especificaciones, código, resultados positivos y negativos, limitaciones y hashes verificables.

**Estado de estas incorporaciones al corte de v1.2.0:** UMC-Ω3 dispone de un protocolo funcional local de registros encadenados y revisión independiente; Metalquimia Singular dispone de un contrato funcional local para comparar juicios explícitos entre dos perspectivas sin agregarlos a una puntuación única. Ambos cuentan con suites de pruebas automatizadas incorporadas al workflow, con suites automatizadas aprobadas en CI para el commit `6d728cd3eb334f685eb418d512cbf509c8e963eb` (push #32 y PR #33). No se afirma validación científica, operación productiva ni conciencia subjetiva. MCR, AR-Ω como sistema completo, SRA-Ω, Neogénesis Axiológica y META-IA Ω permanecen como líneas conceptuales/arquitectónicas más amplias.


### 23.1 Prototipos funcionales incorporados en v1.2.0

- `ceunia/integration/umc3_protocol.py`: clasifica la profundidad estructural N0–N3 de registros de autoobservación enlazados. N3 exige una revisión externa estructuralmente independiente; el hallazgo puede ser confirmado, cuestionado o inconcluso y no equivale a aprobación ni a conciencia.
- `ceunia/integration/metalquimia_singular.py`: conserva identidad de dos perspectivas, registra relaciones explícitas por cada valor esencial, cuenta alineaciones/complementariedades/tensiones/divergencias/desconocidos y enumera valores sin evaluar. No genera ranking ni puntuación agregada.
- `tests/test_umc3_protocol.py` y `tests/test_metalquimia_singular.py`: pruebas de contratos, identidad, incertidumbre, trazabilidad, revisiones y casos incompletos.
- `docs/CEUNIA_UMC3_METALQUIMIA_LAB_V1.md`: especificación, límites y plan de validación.

El resultado N3 significa que se satisfizo la estructura de registro y revisión definida por el protocolo. No implica que el revisor esté de acuerdo, que el contenido sea verdadero o que exista experiencia fenomenológica. Las revisiones y sus hallazgos deben conservarse para auditoría.

### 23.2 Metalquimia Singular Ω Multisingular

La extensión multisingular permite estudiar redes de tres o más perspectivas sin reducirlas a una identidad colectiva ni a una puntuación global.

- `ceunia/integration/metalquimia_multisingular.py`: recibe perspectivas singulares, juicios explícitos por pares y observaciones relacionales con dos o más participantes.
- Cada juicio debe corresponder a dos entidades distintas y a un valor declarado por ambas perspectivas.
- El sistema informa pares posibles, juicios aportados, relaciones por valor y espacios no evaluados. UNKNOWN y ausencia de evaluación permanecen separados.
- Las observaciones relacionales conservan observador, participantes, contexto, fuentes y marca temporal.
- No produce ranking, centralidad, consenso obligatorio ni puntuación axiológica agregada.

La cantidad de pares posibles es (n(n-1)/2). Esta representación es una vista de cobertura y relaciones declaradas, no una medida de armonía, verdad, poder, justicia o calidad moral. La interpretación de cada valor requiere contexto y revisión plural.

La suite `tests/test_metalquimia_multisingular.py` cubre redes de tres perspectivas, cobertura parcial, preservación de UNKNOWN/tensión, duplicados, identidades, restricciones de valores y observaciones multiparticipante. La CI verifica exclusivamente estos casos automatizados.

### 23.3 Clúster Interno de Aprendizaje Evolutivo

CEUNIA separa deliberadamente la evolución observable de la comunicación externa respecto del aprendizaje interno sobre errores y resultados desfavorables.

- **Evolución observable:** comunica avances, capacidades y resultados con evidencia suficiente para el nivel de madurez declarado.
- **Clúster Interno de Aprendizaje Evolutivo:** conserva bajo acceso restringido resultados negativos, nulos, contradictorios e inconclusos, errores, desviaciones, hipótesis descartadas, análisis de causa, transformaciones y reevaluaciones.

El principio operativo es **conservar para aprender; transformar para evolucionar; comunicar con criterio**. Los expedientes internos no se exponen como una vitrina de errores. Se mantienen trazables y versionados para impedir que el aprendizaje se pierda.

El ciclo es Captura → Clasificación → Análisis → Transformación → Reevaluación → Aprendizaje → Promoción. Solo se comunica como avance una capacidad o conclusión que haya superado los criterios correspondientes. La comunicación externa no debe exagerar madurez ni presentar pruebas de software como validación científica.

La política está documentada en `learning/README.md`. Esa carpeta pública contiene únicamente la política, no expedientes ni trazas privadas. La implementación de almacenamiento restringido, control de acceso, auditoría de accesos, retención y automatización permanece pendiente; no se declara operativa.

## 24. Declaración final

CEUNIA propone una evolución inteligente que no se mide únicamente por cuánto produce un sistema, sino por la calidad con que observa, comprende, descubre, decide, coopera, conserva memoria, respeta la libertad y aprende de consecuencias reales.

Su singularidad potencial no reside en reclamar exclusividad sobre cada idea aislada, sino en articularlas en una arquitectura común: tiempo, lenguaje vivo, metacognición, Potercia, Serendipia, singularidades, tríadas, INTER-IA, memoria evolutiva y experiencias concretas como OneClick y Club Social Albedrío.

**CEUNIA no tiene precio: es el precio de toda evolución.**

**En unión y libertad. Co-razón. Co-herencia.**  
**Somos la evolución evolucionando.**
