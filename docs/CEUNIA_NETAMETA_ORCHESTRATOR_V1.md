# CEUNIA NETAMETA Orchestrator v1
**Estado:** propuesta operativa y contrato de coordinación.  
**Modo de trabajo solicitado:** Punto Albedrío + escalado por etapas (“modo Escaloneta”).  
**Límite actual:** el registro de agentes del repositorio declara roles lógicos; no instancia agentes, proveedores ni procesos autónomos.

## 1. Propósito
NETAMETA coordina el trabajo de CEUNIA como una capa de meta-orquestación: observa el estado, descompone objetivos, asigna responsabilidades lógicas, ordena dependencias, evalúa resultados y propone el siguiente escalón. No equivale a desplegar una red de agentes activos ni a habilitar ejecución remota.

## 2. Principio rector: Punto Albedrío
Antes de cada transición de impacto, NETAMETA genera una ficha PA:
- estado y objetivo observados;
- evidencia disponible y calidad;
- opciones viables;
- beneficios, costes, riesgos y reversibilidad;
- impacto sobre privacidad, seguridad, integridad y rumbo;
- recomendación: CONTINUAR, OPTIMIZAR, TRANSFORMAR, ESPERAR, CONSULTAR o ABSTENERSE;
- autorización requerida y responsable.

PA es consultivo. No amplía permisos, no suplanta consentimiento y no convierte una recomendación en acción autorizada.

## 3. Modo Escaloneta: avance por escalones
1. **Arquero / Metaobservador:** comprueba estado, integridad y límites.
2. **Defensa / Custodio de evidencia:** conserva origen, versiones, CER, hashes y resultados negativos.
3. **Mediocampo / Especialistas:** descompone el objetivo y asigna roles por competencia y dependencias.
4. **Enlace / INTER-IA:** prepara contratos e interoperabilidad; no presupone conectores activos.
5. **Delantera / Ejecución:** ejecuta solo acciones autorizadas, reversibles cuando sea posible y con alcance mínimo.
6. **VAR / Auditoría:** contrasta resultado esperado y observado, pruebas, errores y efectos laterales.
7. **Marcador / Aprendizaje:** registra métricas, decisión, resultado, incertidumbre y próximo escalón.

El orden puede iterarse, pero no saltarse las puertas de evidencia, autorización y verificación.

## 4. Enrutamiento lógico inicial
Se apoya en `core/agent_assignments.py`:
- AG-00: coordinación general.
- AG-01: metaobservación y auditoría.
- AG-02: custodia CER y memoria viva.
- AG-03: Punto Albedrío y gobernanza.
- AG-10: arquitectura multiagente y escalado.
- AG-11: INTER-IA e integración.
- AG-14: GitHub y CI/CD.
- AG-19: investigación y benchmarks.
- AG-22: TRUE MODE y Potercia.
- AG-25: LIBÉLULA y PA.

La asignación de un rol es lógica. No prueba que exista una instancia de agente o que ese rol haya ejecutado trabajo.

## 5. Contrato de ciclo de trabajo
`OBSERVAR → DESCOMPONER → PRIORIZAR → ASIGNAR → SIMULAR → PA → AUTORIZAR → EJECUTAR → VERIFICAR → MEDIR → APRENDER → REPLANIFICAR`

Cada tarea debe tener:
- `task_id`, objetivo y criterio de aceptación;
- agente lógico responsable y apoyos;
- dependencias, riesgo y reversibilidad;
- evidencia de entrada y salida;
- estado: `PLANNED | READY | BLOCKED | RUNNING | VERIFIED | FAILED | DEFERRED`;
- métricas aplicables y línea base;
- decisión PA y autorización, cuando corresponda.

## 6. Política de escalado
Escalar una tarea cuando:
- se bloquea por dependencia;
- supera el umbral de riesgo o coste preregistrado;
- la evidencia contradice la hipótesis;
- aparece una oportunidad de mayor valor;
- el resultado no cumple aceptación;
- hay incertidumbre material o falta de autorización.

Al escalar, NETAMETA debe presentar la causa, evidencia, alternativas y coste de continuar. No escalar por volumen de actividad ni por presión de completar.

## 7. Marcador y métricas
Registrar por tarea: eficacia, eficiencia, rumbo, Potercia (capacidad efectiva y componentes de inercia por separado), Metapotercia (regulación), calidad de evidencia, tasa de retrabajo, tiempo de ciclo, coste, defectos, reversibilidad e incidentes. Serendipia y Meta-serendipia se registran como hallazgos con procedencia y verificación, no como impresiones subjetivas.

No sumar unidades incompatibles ni producir un score agregado sin normalización, ponderaciones preregistradas y validación. Ausencia de datos = UNKNOWN, nunca cero. Un resultado negativo permanece en el registro de aprendizaje.

## 8. Seguridad y autonomía
- Mínimo privilegio y separación de funciones.
- Acciones externas, financieras, legales, destructivas o irreversibles requieren autorización explícita apropiada.
- No publicar secretos, credenciales ni datos personales.
- No simular ejecución, despliegue o conexión que no haya ocurrido.
- Todo cambio en repositorios debe quedar asociado a commit, diff, pruebas y estado de CI.
- Ante fallo, detener la cadena afectada, preservar evidencia y proponer recuperación.

## 9. Estado de implementación
- **Disponible en repositorio principal:** registro de perfiles y asignaciones lógicas en `core/agent_assignments.py`.
- **Especificado aquí:** NETAMETA, modo Escaloneta, ciclo PA, escalado y marcador.
- **No demostrado por esta especificación:** runtime multiagente, workers desplegados, ejecución concurrente, proveedor conectado, autonomía persistente o coordinación en segundo plano.
- **Criterio para declarar activación técnica:** runtime observable, al menos dos roles ejecutándose con contratos verificables, trazas CER, controles PA, pruebas de fallo y evidencia de CI/operación.

## 10. Primer objetivo operativo
Usar NETAMETA para cerrar la validación del estándar métrico CEUNIA:
1. auditar el evaluador y su contrato;
2. validar las pruebas y el workflow;
3. comparar las familias métricas contra baselines;
4. producir un informe de resultados reproducibles;
5. mantener el PR en borrador hasta superar criterios de aceptación.
