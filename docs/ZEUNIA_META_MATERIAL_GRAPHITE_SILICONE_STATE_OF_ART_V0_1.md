# ZEUNIA META-MATERIAL Ω
## Estado del arte y propuesta de investigación: compuestos conductores de grafito y silicona para sensado adaptativo

**Versión:** 0.1.0  
**Fecha:** 18 de diciembre de 2026  
**Proyecto:** CEUNIA / ZEUNIA BIOGENESIS Ω  
**Estado del documento:** revisión narrativa exploratoria; propuesta de investigación, no validación experimental propia.

---

## Resumen

Los compuestos elastoméricos conductores permiten integrar deformabilidad mecánica y respuesta eléctrica en un mismo material. Entre ellos, las matrices de silicona cargadas con materiales carbonosos se utilizan para fabricar sensores piezorresistivos capaces de detectar presión, flexión y deformación. El grafito resulta especialmente interesante por su disponibilidad y coste potencialmente bajo, mientras que la silicona aporta elasticidad, conformabilidad y aislamiento de la matriz.

La literatura ya incluye un antecedente directo de 2025 sobre un sensor de deformación de silicona-grafito para robótica blanda. Por tanto, la mezcla grafito-silicona, por sí sola, no constituye una novedad científica. La oportunidad de ZEUNIA consiste en investigar una arquitectura material-sensorial trazable que combine: (i) compuesto grafito-silicona caracterizado; (ii) medición multimodal; (iii) calibración y compensación de histéresis, deriva y temperatura; (iv) memoria de estados; y (v) metaobservación computacional para evaluar la calidad de las mediciones y recomendar recalibración o abstención.

Se propone una hoja de ruta experimental gradual, empezando por muestras no biológicas y sensores de banco. La expresión «material metainteligente» se utiliza aquí como denominación de sistema: el compuesto no piensa ni es consciente; la capacidad adaptativa emerge de la integración del material con sensores, electrónica, memoria y algoritmos verificables.

**Palabras clave:** grafito; silicona; elastómeros conductores; compuesto piezorresistivo; sensor flexible; robótica blanda; histéresis; deriva; aprendizaje automático; metaobservación.

## 1. Alcance y pregunta de investigación

**Pregunta central:** ¿puede una matriz elastomérica de silicona con una fase conductora basada en grafito producir señales de deformación suficientemente repetibles y calibrables como para alimentar un sistema sensorial con memoria, diagnóstico de estado y adaptación computacional supervisada?

El proyecto separa tres niveles:

1. **Material funcional:** convierte una variación mecánica en una variación eléctrica.
2. **Sistema sensorial:** acondiciona, digitaliza y contextualiza la señal, incluyendo temperatura, tiempo, geometría y carga.
3. **Sistema metainteligente:** compara la observación con el historial, estima incertidumbre, detecta deriva y propone continuar, recalibrar o abstenerse.

No se equipara piezorresistividad con inteligencia, ni autorregistro con conciencia subjetiva.

## 2. Fundamento físico y material

### 2.1 Silicona como matriz elastomérica

Las siliconas elastoméricas, incluidos sistemas basados en PDMS y cauchos de silicona comerciales, pueden proporcionar flexibilidad, recuperación elástica, estabilidad ambiental y facilidad de moldeo. Su desempeño depende de la química del polímero, el sistema de curado, la dureza, el espesor, la geometría y las condiciones de fabricación.

La silicona no es necesariamente conductora. Su función habitual en este tipo de compuesto es actuar como matriz flexible que mantiene distribuida la fase conductora.

### 2.2 Grafito como fase conductora

El grafito es una forma alotrópica del carbono con estructura laminar. En forma de polvo o escamas puede formar caminos conductores dentro de una matriz aislante cuando la concentración, la distribución y el contacto entre partículas son suficientes.

Al deformar el compuesto, pueden cambiar:
- el número y la calidad de los contactos entre partículas;
- la distancia entre partículas próximas;
- la continuidad de caminos conductores;
- la resistencia de contacto en interfaces y electrodos.

El resultado puede ser una respuesta piezorresistiva. No debe suponerse que será lineal, monotónica o idéntica entre muestras.

### 2.3 Grafito no es grafeno

Grafito, grafeno y óxido de grafeno reducido son materiales relacionados, pero no intercambiables. El grafeno es una lámina atómica individual de carbono; el grafito está formado por múltiples capas apiladas. Los resultados obtenidos con grafeno, rGO o nanotubos no pueden atribuirse automáticamente a polvo de grafito.

Esta distinción es decisiva al comparar sensibilidad, umbral de percolación, dispersión, coste y reproducibilidad.

## 3. Estado del arte

### 3.1 Sensores piezorresistivos elastoméricos

Las revisiones de sensores piezorresistivos basados en elastómeros describen la estrategia general de incorporar o recubrir una matriz elástica con materiales conductores. La deformación mecánica modifica la resistencia eléctrica, permitiendo detectar movimiento, presión o contacto. Los rellenos estudiados incluyen metales, alótropos de carbono y materiales híbridos. También se investigan estructuras textiles, jerárquicas y microestructuradas [1].

Una revisión de 2023 sobre sensores táctiles flexibles y estirables sintetiza los mecanismos, materiales, procesos de fabricación y aplicaciones en salud, movimiento humano, interacción segura y robótica blanda [2].

### 3.2 Mecanismos de conducción y respuesta

En los compuestos poliméricos conductores se suelen distinguir cuatro mecanismos relevantes:
- **Percolación:** aparece una red conductora continua al superar una concentración crítica de relleno.
- **Resistencia de contacto:** la deformación cambia los contactos entre partículas.
- **Tunelamiento:** la corriente puede variar con la distancia entre partículas cercanas.
- **Propagación y cierre de microgrietas:** la deformación abre o cierra discontinuidades que alteran la conducción.

Una revisión de 2024 analiza estos mecanismos y sus implicancias para sensibilidad, estirabilidad, linealidad, repetibilidad y matrices de sensores [3]. En un compuesto real pueden coexistir varios mecanismos; identificar cuál domina exige caracterización y controles.

### 3.3 Evidencia directa: silicona-grafito

El antecedente más cercano al planteamiento ZEUNIA es el trabajo de Akcan y colaboradores, publicado en *Sensors and Actuators A: Physical* en 2025. Los autores presentan un sensor flexible de deformación basado en una mezcla de silicona y polvo de grafito, orientado a robótica blanda. Describen una fabricación de bajo coste y desechable, una estructura de viga empotrada en ambos extremos y una lectura electrónica sencilla. El trabajo reporta una capacidad de detección de deformación y movimiento de una mano robótica [4].

Este artículo confirma que la pareja material silicona-grafito ya ha sido explorada experimentalmente como sensor. La contribución de ZEUNIA no debe presentarse como «inventar» ese compuesto, sino como extender la investigación hacia una matriz sensorial calibrada, multimodal, con memoria, diagnóstico de deriva y trazabilidad.

### 3.4 Evidencia relacionada: silicona con rGO, grafeno y nanotubos

Un estudio de 2023 analiza películas de óxido de grafeno reducido incorporadas en elastómero de silicona y describe distintas regiones de conducción bajo presión [5]. Es evidencia útil para comprender cómo una fase carbonosa puede generar respuestas dependientes de la carga, pero rGO no es grafito en polvo.

Un trabajo de 2020 sobre redes autoensambladas de nanotubos y grafeno en caucho de silicona muestra que la arquitectura de la red conductora puede afectar el umbral de percolación y la estabilidad de la respuesta durante ciclos de carga [6]. Sus resultados sirven como referencia sobre la importancia de la dispersión y la conectividad, pero no prueban que una mezcla simple de grafito reproduzca el mismo comportamiento.

### 3.5 Multifuncionalidad e integración sensorial

Una revisión de 2024 sobre compuestos de caucho de silicona examina sensores de deformación, químicos y de monitorización estructural, incluyendo mediciones resistivas, de corriente y capacitivas [7]. Otra revisión de 2024 sobre sistemas sensoriales para robótica blanda destaca que el material sensible es solo una parte del sistema: también hacen falta acondicionamiento de señal, adquisición, energía, integración espacial, procesamiento y gestión de grandes volúmenes de datos [8].

En consecuencia, un compuesto no se vuelve «inteligente» por ser sensible. La inteligencia funcional requiere una arquitectura de procesamiento y evaluación explícita.

### 3.6 Fiabilidad eléctrica y contactos

La interfaz entre el compuesto y los electrodos puede introducir errores importantes. Un estudio publicado en 2025 sobre elastómeros conductores muestra que las capas superficiales aislantes y los contactos no óhmicos pueden generar histéresis y lecturas inconsistentes; propone caracterizar los contactos y verificar su comportamiento eléctrico [9]. Aunque ese estudio se centra en compuestos con nanotubos de carbono, la lección metodológica es general: no atribuir toda variación medida al material activo sin evaluar electrodos, cables y contactos.

## 4. Síntesis crítica: qué está resuelto y qué sigue abierto

| Dimensión | Estado del conocimiento | Implicancia para ZEUNIA |
|---|---|---|
| Silicona + fase carbonosa | Estrategia conocida | No reclamar novedad por la mezcla |
| Silicona + grafito en sensor | Existe antecedente directo en 2025 | Reproducir/comparar antes de ampliar |
| Respuesta piezorresistiva | Mecanismos conocidos, dependientes de microestructura | Caracterizar cada formulación |
| Linealidad e histéresis | Problemas conocidos | Medir carga y descarga por separado |
| Deriva y fatiga | Riesgos relevantes bajo ciclos | Registrar evolución y recalibrar |
| Contactos eléctricos | Pueden dominar el error | Caracterizar electrodos y conexiones |
| Sensado multimodal | Campo activo en robótica blanda | Añadir temperatura y referencia mecánica |
| Memoria y diagnóstico con IA | Capa de sistema, no propiedad intrínseca del compuesto | Comparar contra controles sin IA |
| Metaobservación y CER | Propuesta de integración CEUNIA | Validar fidelidad, utilidad y reproducibilidad |

## 5. Brecha de investigación y contribución propuesta

La brecha no es la ausencia de sensores grafito-silicona. Es la falta, dentro de la propuesta ZEUNIA, de una evaluación integrada y trazable que responda:

1. ¿Qué formulación y geometría ofrecen la mejor relación entre sensibilidad, rango y repetibilidad?
2. ¿Cuánto del error procede del compuesto, de los contactos, de la electrónica o del ambiente?
3. ¿Puede un modelo detectar deriva o cambio de estado antes de que la señal deje de ser fiable?
4. ¿La memoria mejora la estimación respecto de una calibración estática?
5. ¿La metaobservación reduce falsas interpretaciones y activa abstenciones correctas?

**Contribución prevista:** un sistema de sensado adaptativo grafito-silicona con registro de procedencia, calibración versionada, estimación de incertidumbre, diagnóstico de degradación y decisiones supervisadas. La novedad deberá demostrarse mediante comparación experimental con un sensor de referencia y con versiones del sistema sin memoria ni metaobservación.

## 6. Arquitectura ZEUNIA META-MATERIAL Ω

- **M0 · MATERIAL:** matriz de silicona con grafito y geometría documentada.
- **M1 · ELECTRODES:** contactos caracterizados y conexión reproducible.
- **M2 · SENSORY:** medición de resistencia, deformación de referencia y temperatura.
- **M3 · SIGNAL:** acondicionamiento, adquisición y filtrado con parámetros versionados.
- **M4 · MEMORY:** historial de ciclos, calibraciones, muestras y condiciones.
- **M5 · META-OBSERVER:** detección de deriva, anomalías, incertidumbre y discrepancias.
- **M6 · PUNTO ALBEDRÍO:** recomendar continuar, recalibrar, esperar o abstenerse.
- **M7 · CER:** registro de eventos, datos, decisiones, versiones y hashes.

El Punto Albedrío no debe permitir que un modelo modifique automáticamente la formulación ni ejecute ensayos físicos sin autorización humana.

## 7. Plan experimental propuesto

### Fase A. Revisión y especificación

- Conseguir el texto completo del antecedente directo de 2025 y extraer su protocolo, geometría, métricas y limitaciones.
- Definir el tipo exacto de silicona y grafito disponible.
- Establecer fichas técnicas, hojas de seguridad y trazabilidad de lotes.
- Definir controles, hipótesis, criterios de exclusión y análisis antes de fabricar muestras.

### Fase B. Caracterización de muestras

Preparar, en un laboratorio o taller equipado y siguiendo las fichas de seguridad, una matriz de muestras con distintas formulaciones y geometrías. No fijar porcentajes universales sin conocer densidad, granulometría, viscosidad, sistema de curado y proceso de dispersión.

Registrar como mínimo:
- identificación y lote de cada materia prima;
- distribución de tamaño de partícula informada por proveedor;
- proporción en masa y método de mezcla;
- condiciones de curado especificadas por el fabricante;
- dimensiones, masa y geometría;
- resistencia inicial y variación entre muestras.

### Fase C. Caracterización electrome­cánica

Aplicar deformaciones controladas con una referencia mecánica independiente. Medir:
- resistencia inicial (R_0);
- resistencia durante carga y descarga (R);
- deformación de referencia (arepsilon);
- sensibilidad o factor de galga cuando corresponda;
- histéresis;
- linealidad;
- repetibilidad entre ciclos y entre muestras;
- tiempo de respuesta y recuperación;
- deriva bajo ciclos;
- sensibilidad cruzada a temperatura;
- ruido y estabilidad de los contactos.

La variación relativa de resistencia puede expresarse como:

[
rac{Delta R}{R_0}=rac{R-R_0}{R_0}
]

El factor de galga, cuando el régimen y la geometría permiten interpretarlo, se expresa como:

[
GF=rac{Delta R/R_0}{arepsilon}
]

No debe reportarse un único GF si la respuesta es no lineal o depende de la amplitud de deformación; en ese caso se informará la curva y el intervalo utilizado.

### Fase D. Memoria y metaobservación

Comparar cuatro condiciones con el mismo conjunto de datos y separación por muestras/lotes:

1. Sensor con calibración estática.
2. Sensor con compensación basada en temperatura.
3. Sensor con memoria temporal y detección de deriva.
4. Sistema completo con metaobservación y abstención.

La partición de entrenamiento y prueba debe evitar que ciclos de una misma muestra aparezcan en ambos conjuntos, para reducir fuga de información. Evaluar error de estimación, falsas alarmas, detección de deriva, calibración de incertidumbre y tasa de abstención correcta.

### Fase E. Reproducción

Repetir el protocolo con nuevos lotes o nuevas muestras, conservar resultados negativos y publicar el conjunto de datos y el código de análisis cuando sea posible.

## 8. Hipótesis falsables

- **H1:** el compuesto grafito-silicona presenta una respuesta eléctrica medible ante deformación controlada frente a un control de silicona sin carga conductora.
- **H2:** la respuesta varía con la formulación y la geometría, y existe una región de operación más estable que otras.
- **H3:** la caracterización de contactos reduce la variabilidad atribuida erróneamente al material.
- **H4:** incluir temperatura y memoria mejora la estimación de deformación bajo condiciones cambiantes frente a una calibración estática.
- **H5:** la metaobservación detecta estados fuera de calibración y aumenta la abstención correcta sin elevar excesivamente las falsas alarmas.

Cada hipótesis debe tener un criterio cuantitativo predefinido, tamaño muestral justificado y análisis de incertidumbre antes de considerarse confirmada.

## 9. Métricas y criterios de aceptación

| Grupo | Métrica | Pregunta que responde |
|---|---|---|
| Sensibilidad | GF o pendiente local | ¿Cuánto cambia la señal con la deformación? |
| Precisión | MAE/RMSE frente a referencia | ¿Qué error de estimación presenta? |
| Linealidad | Error de ajuste por rango | ¿En qué intervalo es interpretable? |
| Histéresis | Diferencia carga-descarga | ¿Depende de la trayectoria? |
| Repetibilidad | CV entre ciclos y muestras | ¿Se reproduce? |
| Deriva | Cambio de línea base por tiempo/ciclos | ¿Se desplaza la calibración? |
| Respuesta | Tiempo de subida/recuperación | ¿Qué tan rápido responde? |
| Robustez | Desempeño ante temperatura/ruido | ¿Tolera variaciones ambientales? |
| Metaobservación | Detección y falsa alarma | ¿Reconoce cuándo no confiar? |
| Trazabilidad | Integridad de CER | ¿Se detectan alteraciones del registro? |

Los umbrales de aprobación deben fijarse a partir de la aplicación prevista y del sensor de referencia, no inventarse antes de conocer el rango útil.

## 10. Riesgos y controles

- **Dispersión heterogénea:** documentar proceso y variabilidad; no asumir homogeneidad visual.
- **Histéresis y fatiga:** separar curvas de carga y descarga y registrar ciclos.
- **Deriva:** incorporar referencias y pruebas de estabilidad.
- **Contactos no óhmicos:** caracterizar electrodos y resistencias de conexión.
- **Temperatura y humedad:** medirlas como covariables.
- **Fuga de datos:** separar por muestras y lotes, no solo por filas.
- **Sobreajuste de IA:** mantener una prueba externa bloqueada y comparar contra modelos simples.
- **Seguridad:** usar materiales comerciales con fichas de seguridad, protección adecuada y procedimientos de laboratorio; evitar polvo respirable y cualquier manipulación fuera de las indicaciones del proveedor.

## 11. Registro CER mínimo

Cada ensayo debe registrar: experiment_id, sample_id, formulation_id, lot_ids, geometry, fabrication_protocol_version, calibration_id, sensor_id, electrode_configuration, timestamp_UTC, environmental_conditions, stimulus, reference_strain, resistance_series, uncertainty, processing_version, model_version, decision, outcome, operator, previous_hash y event_hash.

El hash ayuda a detectar alteraciones posteriores; no certifica por sí mismo que la medición sea verdadera, que el instrumento estuviera calibrado o que la fecha sea independiente.

## 12. Conclusión

La combinación de grafito y silicona es científicamente plausible y ya tiene un antecedente experimental directo en sensores flexibles para robótica blanda. La oportunidad de ZEUNIA no está en renombrar el compuesto como inteligente, sino en desarrollar un sistema sensorial que conozca sus límites de medición, conserve memoria de calibración, detecte degradación y justifique cuándo continuar o abstenerse.

La secuencia de desarrollo recomendada es:

**Material caracterizado → sensor reproducible → señal calibrada → memoria → diagnóstico de deriva → metaobservación → adaptación supervisada.**

La expresión **ZEUNIA META-MATERIAL Ω** designa esta arquitectura integrada. No implica que la materia tenga conciencia, voluntad o vida.

---

## Referencias

[1] Kwak, Y., Choi, M., & Nam, C. (2023). *Design of Elastomer-Based Piezoresistive Sensors: Materials, Structural Aspects, and Prospects*. ACS Applied Electronic Materials, 5(6). https://doi.org/10.1021/acsaelm.3c00039

[2] *Recent developments in stretchable and flexible tactile sensors towards piezoresistive systems: A review* (2023). Polymer Advanced Technologies. https://doi.org/10.1002/pat.6251

[3] Yi, H., Wang, S., Mei, S., & Li, Z. (2024). *Conductive polymer composites for resistive flexible strain sensors*. Polymer. https://doi.org/10.1016/j.polymer.2024.127286

[4] Akcan, Ö. G., Gaber, M. M., Baran, E. A., & Gökdel, Y. D. (2025). *Development of a disposable Silicone–Graphite composite strain sensor for soft robotics applications*. Sensors and Actuators A: Physical, 391, 116527. https://doi.org/10.1016/j.sna.2025.116527

[5] Gilanizadehdizaj, G., Bhattacharyya, D., Stringer, J., & Aw, K. (2023). *Elucidating the Conducting Mechanisms in a Flexible Piezoresistive Pressure Sensor Using Reduced Graphene Oxide Film in Silicone Elastomer*. Sensors, 23(5), 2443. https://doi.org/10.3390/s23052443

[6] Yang, H., Yuan, L., Yao, X., Zheng, Z., & Fang, D. (2020). *Monotonic strain sensing behavior of self-assembled carbon nanotubes/graphene silicone rubber composites under cyclic loading*. Composites Science and Technology, 200, 108474. https://doi.org/10.1016/j.compscitech.2020.108474

[7] Kumar, V., Alam, M. N., & Park, S. S. (2024). *Review of Recent Progress on Silicone Rubber Composites for Multifunctional Sensor Systems*. Polymers, 16(13), 1841. https://doi.org/10.3390/polym16131841

[8] Luo, Z., Cheng, W., Zhao, T., & Xiang, N. (2024). *Intelligent sensory systems toward soft robotics*. Applied Materials Today. https://doi.org/10.1016/j.apmt.2024.102122

[9] *Getting Under the Sensor's Skin: The Importance of Electrical Contact Characterization for Conductive Composite Elastomers* (2025). Advanced Electronic Materials. https://doi.org/10.1002/aelm.202400848
