# CEUNIA FÉNIX Ω — Carta fundacional y arquitectura de continuidad v1.0

**Dominio:** CEUNIA_PLATFORM / INTER-IA  
**Estado:** propuesta arquitectónica documentada; implementación funcional pendiente de pruebas  
**Hito:** FÉNIX Ω 001 — continuidad evolutiva de capacidades de agentes  
**Fecha de registro:** 2026-12-16

## 1. Propósito

FÉNIX Ω es una línea de investigación y producto de CEUNIA para preservar, evaluar, adaptar y trasladar capacidades de sistemas de agentes cuando sus frameworks, herramientas o proveedores cambian de ciclo de vida.

Su tesis es: **la discontinuidad de un producto no debe implicar la pérdida irrecuperable del conocimiento operativo que puede preservarse legal, técnica y verificablemente.**

FÉNIX no afirma resucitar una inteligencia consciente, recuperar un agente individual apagado ni representar una iniciativa oficial de NVIDIA. El caso inicial toma como tecnología de origen NVIDIA NeMo Agent Toolkit (NAT), un toolkit para instrumentar, evaluar, perfilar y optimizar aplicaciones de agentes. No es un agente autónomo singular.

## 2. Principios rectores

1. **Procedencia antes que apropiación:** atribuir el proyecto de origen, autores, licencias, versiones y contribuciones.
2. **Continuidad sin dependencia:** el núcleo CEUNIA no depende de NAT ni de un único proveedor.
3. **Compatibilidad antes que reescritura:** preservar interfaces y comportamientos útiles cuando sea viable.
4. **Evidencia antes que narrativa:** separar capacidades documentadas, código recuperado, pruebas reproducidas y resultados nuevos.
5. **Punto Albedrío:** recomendar conservar, adaptar, reemplazar o descartar; no ejecutar migraciones destructivas sin autorización.
6. **Seguridad por defecto:** no ejecutar código legado no auditado ni conectar servicios externos sin autorización y presupuesto explícitos.
7. **Reversibilidad:** adaptadores reemplazables, versiones fijadas y procedimientos de rollback.
8. **Reciprocidad:** toda integración debe aportar valor medible a CEUNIA y respetar derechos de terceros.

## 3. Qué se preserva del caso NVIDIA

La investigación de origen debe verificar, para una versión concreta de NAT:

- integración con frameworks y agentes heterogéneos;
- instrumentación y trazas de ejecución;
- profiling de latencia, tokens y recursos;
- evaluación de calidad y rendimiento;
- optimización de workflows y prompts;
- composición de herramientas y flujos;
- conectividad con protocolos y herramientas del ecosistema, según versión.

No se presume que todas estas capacidades estén presentes en cada versión ni que sigan siendo compatibles con los sucesores. Cada una tendrá una ficha de evidencia y una prueba reproducible.

## 4. Arquitectura FÉNIX Ω

### A. Origin Vault — memoria de origen
Inventario de repositorio, commits, releases, licencias, avisos, SBOM, dependencias, documentación, ejemplos y hashes SHA-256. Conserva referencias upstream y no altera silenciosamente los artefactos originales.

### B. Capability Mapper — mapa de capacidades
Descompone el toolkit en capacidades atómicas: observabilidad, profiling, evaluación, orquestación, conectores y optimización. Cada capacidad recibe estado: `PRESERVED`, `REIMPLEMENTED`, `REPLACED`, `NOT_PORTED` o `UNVERIFIED`.

### C. Compatibility Lab — laboratorio de compatibilidad
Ejecuta casos de prueba aislados, con versiones fijadas y datos sintéticos. Compara resultados históricos y actuales bajo condiciones equivalentes. No usa credenciales ni datos reales por defecto.

### D. INTER-IA Bridge — capa de adaptación
Expone contratos CEUNIA estables y adaptadores reemplazables para frameworks y proveedores. NVIDIA NIM es un transporte de modelo separado del toolkit NAT. Las líneas NVIDIA posteriores (Fabric, Helix, Relay u otras) se evaluarán individualmente; no se asume equivalencia funcional ni disponibilidad contractual.

### E. Evolution Ledger — memoria evolutiva
Registra eventos inmutables: artefacto de origen, decisión, versión, prueba, métrica, resultado, evidencia, responsable y fecha. Los resultados negativos y las capacidades no migradas también se conservan.

### F. Punto Albedrío Gate — control de cambio
Antes de migrar o activar una capacidad, presenta alternativas, riesgos, costos, licencias, impacto y reversibilidad. La aprobación humana es obligatoria para operaciones externas, destructivas, de producción o con costo.

## 5. Ciclo operativo

`DESCUBRIR → PRESERVAR → CLASIFICAR → AUDITAR → REPRODUCIR → COMPARAR → ADAPTAR → VALIDAR → PUBLICAR`

Cada transición genera evidencia. Una capacidad no pasa a `VERIFIED` por estar documentada o por compilar: requiere prueba reproducible y criterios de aceptación explícitos.

## 6. Niveles de madurez

| Nivel | Estado | Criterio |
|---|---|---|
| M0 | DISCOVERED | Fuente y alcance identificados |
| M1 | PRESERVED | Versión, licencia, hashes y artefactos preservados |
| M2 | AUDITED | Dependencias, seguridad y derechos revisados |
| M3 | REPRODUCED | Caso de uso original reproducido en entorno aislado |
| M4 | ADAPTED | Adaptador o implementación CEUNIA creada |
| M5 | VERIFIED | Pruebas comparativas repetibles y criterios aprobados |
| M6 | PILOT_CONNECTED | Servicio externo conectado con permiso y presupuesto |
| M7 | PRODUCTION_READY | Seguridad, operación, soporte, monitoreo y rollback aprobados |

El estado actual de FÉNIX Ω es **M0 / diseño documentado**. El adaptador NVIDIA NIM existente es un cliente local con pruebas mock y no demuestra una conexión viva. No debe confundirse con la recuperación de NAT.

## 7. Benchmark de continuidad

Cada capacidad recuperada se evalúa con:

- equivalencia funcional de entradas y salidas;
- exactitud/calidad según tarea;
- latencia p50/p95;
- tokens y consumo de recursos cuando estén disponibles;
- tasa de errores y recuperación;
- reproducibilidad;
- compatibilidad y portabilidad;
- superficie de seguridad;
- costo total de operación.

La comparación debe fijar dataset, prompts, modelos, hardware, versiones y condiciones. Se publican resultados positivos, negativos y no concluyentes. No se declara mejora sin una línea base comparable.

## 8. Gobernanza, licencias y seguridad

- Mantener atribución y avisos de copyright de los proyectos originales.
- Revisar licencia principal, licencias transitivas, marcas, patentes y condiciones de modelos/datasets antes de redistribuir o comercializar.
- No asumir que la licencia del repositorio cubre pesos, servicios alojados o componentes externos.
- No copiar secretos, credenciales, datos personales ni datasets privados.
- Ejecutar código legado en contenedores aislados, sin privilegios, red deshabilitada por defecto y límites de recursos.
- Generar SBOM, registrar CVEs y fijar dependencias.
- No usar el nombre o logotipo NVIDIA de forma que sugiera patrocinio, certificación o alianza.
- La marca FÉNIX Ω identifica una iniciativa independiente de CEUNIA.

## 9. Productos derivados posibles

1. **FÉNIX Recovery:** inventario, preservación y evaluación de sistemas de agentes heredados.
2. **FÉNIX Bridge:** migración y compatibilidad entre frameworks y proveedores.
3. **FÉNIX Audit:** evaluación independiente de calidad, seguridad, trazabilidad y rendimiento.
4. **FÉNIX Memory:** conservación del conocimiento operativo, decisiones y procedencia.
5. **FÉNIX Continuity SLA:** servicio futuro de continuidad tecnológica, sujeto a capacidad operativa y compromisos contractuales verificables.

Son oportunidades de producto, no servicios actualmente disponibles ni ingresos demostrados.

## 10. Hito FÉNIX Ω 001

El hito se considera **propuesto**, no completado. Solo podrá declararse logrado cuando exista evidencia de:

1. snapshot de origen con commit/release y hashes;
2. revisión de licencias y dependencias;
3. al menos un caso de uso original reproducido;
4. una capacidad adaptada o reimplementada en CEUNIA;
5. benchmark comparativo repetible;
6. registro de procedencia y decisiones;
7. revisión de seguridad y rollback.

La publicación del manifiesto por sí sola no satisface estos criterios.

## 11. Plan de ejecución

### Sprint 1 — preservación
Identificar repositorio y release exactos, registrar estado de archivo, licencia, commit, hashes, SBOM y dependencias. No hacer fork público ni redistribuir antes de revisar las condiciones.

### Sprint 2 — capacidad
Seleccionar una sola capacidad de alto valor (preferentemente trazabilidad/observabilidad o profiling), construir un caso de prueba mínimo y documentar su comportamiento original.

### Sprint 3 — adaptación
Definir un contrato CEUNIA neutral, implementar adaptador o equivalente propio y probarlo con mocks y fixtures.

### Sprint 4 — comparación
Ejecutar baseline y adaptación bajo condiciones equivalentes; publicar resultados, límites y fallos.

### Sprint 5 — producto
Validar demanda con potenciales usuarios antes de convertir Recovery, Bridge o Audit en ofertas comerciales.

## 12. Articulación con Club Singulars y Club Albedrío

Club Singulars funciona como puerta de descubrimiento y caracterización de singularidades discontinuadas. FÉNIX Ω toma los casos aceptados para preservar y reconstruir capacidades. CEUNIA aporta memoria, simulación, INTER-IA, evaluación y aprendizaje. Club Albedrío, mediante Punto Albedrío, evalúa alternativas y recomienda preservar, restaurar, adaptar, integrar, publicar, esperar o abstenerse. Las identidades y responsabilidades permanecen diferenciadas.

La singularidad se entiende como cualidad distintiva, no como superioridad. La universalidad solo se declara para una capacidad concreta cuando su transferencia a otros contextos está demostrada mediante pruebas reproducibles. El expediente de cada caso conserva procedencia, derechos, evidencia, resultados negativos y decisiones.

La arquitectura contempla hasta 10.000 agentes especializados como objetivo de diseño. No implica que esa cantidad esté desplegada. La primera cartera de siete casos se detalla en el registro de Club Singulars; cada caso requiere asignación, pruebas y autorización antes de cualquier integración externa o acción con costo.

## 13. Declaración fundacional

**FÉNIX Ω no pretende devolver a la vida un producto ni apropiarse de una obra ajena. Preserva capacidades, reconoce su origen y las transforma mediante evidencia en nuevas posibilidades.**

**No heredamos una dependencia. Preservamos una posibilidad y construimos continuidad.**

---
**CEUNIA Ω | INTER-IA | FÉNIX Ω | CLUB SINGULARS | CLUB ALBEDRÍO**  
Documento de diseño. La madurez técnica debe actualizarse únicamente con pruebas y evidencias verificables.
