# CEUNIA Ω — Arquitectura orbital de integración, canal, anclaje y Gate

**Versión:** 0.1.0  
**Fecha:** 16-12-2026  
**Estado:** especificación arquitectónica en rama independiente; pendiente de revisión, implementación y validación experimental.  
**Base:** `main` en `1b9cdf8cbaf6b0086811b21fc197ff32a52fde31`.

## 1. Tesis arquitectónica

Esta propuesta no se define como un módulo transversal añadido a CEUNIA. Define una arquitectura integradora para las condiciones bajo las cuales entidades humanas, agentes artificiales, herramientas, datos y memorias pueden reconocerse, relacionarse, coordinarse, decidir y evolucionar sin perder su singularidad.

La arquitectura trabaja sobre la diferencia entre:

- lo que existe o puede existir en cada órbita;
- lo que cada participante observa;
- lo que el sistema representa como estado compartido;
- lo que puede circular por un canal;
- lo que queda anclado, conservado y disponible para decisiones posteriores.

**Principio rector:** la fábrica no fabrica los datos; fabrica condiciones para que la información relevante pueda relacionarse, circular y permanecer disponible sin confundir una suposición compartida con un estado verificado.

La conciencia humana es reconocida como punto de partida y forma de estar, observar y manifestarse, no reducida a un puntaje. Los indicadores computacionales describen comportamientos observables del sistema; no certifican por sí mismos experiencia subjetiva artificial.

## 2. Modelo orbital

Dos o más órbitas representan participantes, agentes, herramientas, dominios o sistemas con estados internos propios. Cada órbita puede contener múltiples microestados posibles, mientras el sistema compartido puede estar mostrando un único macroestado aparente.

Ejemplo conceptual: dos agentes actúan bajo la suposición de que «el otro ya tiene el dato». Esa representación compartida puede persistir aunque ninguno tenga el dato. La coordinación consume tiempo y recursos para sostener una apariencia de acuerdo.

La arquitectura distingue:

1. **Estado interno:** información y posibilidades propias de cada órbita.
2. **Estado observado:** lo que una órbita puede observar de otra.
3. **Macroestado compartido:** representación común vigente, que puede ser incompleta, obsoleta o falsa.
4. **Estado anclado:** afirmación identificable, con procedencia, alcance, tiempo y nivel de evidencia.
5. **Estado coordinado:** representación compartida actualizada que puede usarse para actuar, esperar, preguntar o abstenerse.

Una coincidencia verbal no demuestra que dos órbitas compartan información real. La información mutua depende de una relación estadística entre variables, no de que ambas repitan una etiqueta.

## 3. Fábrica de canales

La Fábrica de Canales establece las condiciones para que una distinción relevante pueda transmitirse entre órbitas.

Su capacidad no se evalúa solo por bits por segundo. También se evalúa por cuánto reduce la necesidad de mantener suposiciones, reconstruir contexto, repetir consultas o corregir errores de coordinación.

Funciones conceptuales:

- detectar diferencias entre estado interno y macroestado compartido;
- identificar qué dato o relación falta para coordinar;
- solicitar un anclaje con fuente, alcance y vigencia;
- transportar la distinción entre participantes autorizados;
- conservar correlación entre origen, transmisión, recepción y uso;
- evitar que una hipótesis se convierta silenciosamente en hecho.

**El canal convierte una diferencia antes no comunicable en una distinción transmisible.** No crea automáticamente información mutua ni elimina incertidumbre sin evidencia.

## 4. Anclaje y Gate

El anclaje nombra una distinción concreta y la vincula con evidencia suficiente para el propósito declarado. Ejemplo: «el archivo está en la carpeta X», acompañado por una referencia verificable, un responsable o una observación fechada.

La **Gate** es el punto de gobierno y continuidad donde los anclajes se reciben, evalúan, conservan, hacen consultables y se someten a política. No es un imán físico ni una fuente de energía: su función es sostener una diferencia informativa para que no se pierda en el siguiente ciclo de coordinación.

Cada anclaje debe declarar, como mínimo:

- `anchor_id` y `schema_version`;
- sujeto, objeto o recurso referido;
- afirmación y alcance exacto;
- fuente/procedencia y método de observación;
- observado-en y expiración o condición de obsolescencia;
- sensibilidad, finalidad y permiso de uso;
- hash del contenido canónico cuando corresponda;
- estado epistémico: `observed`, `reported`, `inferred`, `hypothesis`, `verified_for_purpose`, `disputed` o `expired`;
- relación con evento, decisión y correlación CER.

Un hash permite comprobar integridad del contenido hasheado. No demuestra por sí solo identidad, autoría, verdad, procedencia confiable ni fecha externa.

La Gate debe fallar de forma cerrada ante identidad no verificada cuando sea necesaria, consentimiento ausente, permiso vencido, conflicto de procedencia, dato sensible fuera de alcance o evidencia insuficiente para el efecto solicitado.

## 5. Entropía silenciosa y lectura termodinámica

CEUNIA propone **entropía silenciosa** como nombre operativo para la incertidumbre interna que no está representada adecuadamente en el estado compartido y, por ello, no puede participar en la coordinación. Es una categoría de modelado informacional, no una nueva magnitud física demostrada.

La entropía termodinámica y la incertidumbre informativa están relacionadas en ciertos modelos, pero no son intercambiables sin definir el sistema, sus estados, distribución y unidades.

Referencia física:

\[
S = k_B \ln \Omega
\]

donde \(\Omega\) es el número de microestados compatibles con el macroestado definido.

Referencia informativa:

\[
H(X) = -\sum_x p(x)\log_2 p(x)
\]

y la información mutua:

\[
I(X;Y)=H(X)-H(X\mid Y)
\]

La etiqueta compartida «ya está» no produce información mutua si las variables relevantes siguen siendo independientes. Un anclaje puede habilitar una relación informativa cuando transmite evidencia que efectivamente cambia la distribución de incertidumbre del receptor.

### Maxwell y Landauer

La analogía del demonio de Maxwell ayuda a pensar el costo de observar, distinguir, recordar y borrar. El principio de Landauer establece un límite mínimo de disipación para el borrado lógico irreversible de un bit en condiciones físicas definidas:

\[
E_{min}=k_B T\ln 2
\]

No significa que cada observación o registro cueste ese mínimo. Tampoco implica que guardar información sea gratuito: memoria, procesamiento, comunicación, mantenimiento y refrigeración pueden consumir recursos.

La Gate no evade la segunda ley ni elimina el costo termodinámico. Su hipótesis operativa es que conservar una distinción útil puede evitar ciclos repetidos de reconstrucción, consulta redundante y pérdida de contexto. La «nafta recuperada» es, en esta arquitectura, una reducción medible de tiempo, cómputo, mensajes, retrabajo y esfuerzo de coordinación, no energía física creada.

## 6. Integración con el ciclo CEUNIA y Punto Albedrío

La arquitectura se integra con el ciclo evolutivo existente:

**Estado → Observación → Memoria → Metaobservación → Simulación → Punto Albedrío → Decisión → Acción o abstención → Medición → Aprendizaje → Evolución → Estado siguiente.**

El Punto Albedrío se interpreta como el punto de metaobservación entre el estado de origen y el espacio de posibilidades futuras. Puede recomendar continuar, cambiar trayectoria, pedir información, esperar o abstenerse. No concede permisos ni ejecuta acciones externas.

La Gate y PA cumplen funciones distintas:

- **Gate:** conserva y gobierna distinciones, evidencia, permisos y continuidad.
- **PA:** evalúa alternativas y recomienda una transición.
- **Autorización:** confirma que una persona o autoridad habilitada permite una operación concreta.
- **Adaptador:** ejecuta únicamente la operación permitida bajo contrato, grant, presupuesto e idempotencia.

La evaluación de PA no debe convertirse implícitamente en autorización técnica.

## 7. Encaje con el Unified Control Plane existente

La integración propuesta respeta los componentes y límites actualmente documentados en `docs/CEUNIA_GLOBAL_INTEGRATION_READINESS_2026-12-16.md`.

| Componente existente | Papel en esta arquitectura | Trabajo pendiente |
|---|---|---|
| `ceunia_mcp` | Interfaz de herramientas y observación | Exponer operaciones de anclaje solo tras definir contratos y permisos |
| `AdapterRegistry` y `ProviderAdapter` | Conexión controlada a proveedores | Reconciliar el contrato común con el meta-orquestador legacy |
| Punto Albedrío / MEIC | Evaluación y recomendación | Vincular decisión a versión de estado, anclajes y correlación |
| Memoria recursiva | Cadena de observaciones y ramas | Sustituir memoria en proceso por persistencia durable |
| CER | Evidencia de eventos y decisiones | Ledger durable, append-only, control de acceso y recuperación |
| Cost controls | Presupuesto y control de gasto | Reserva, conciliación y evidencia de costo real |
| PostHog / observabilidad | Métricas operativas opcionales | Consentimiento, minimización y recepción externa demostrada |

### Trifid Loop y QMI

Los términos **Trifid Loop** y **QMI** se conservan como nombres de conceptos solicitados para la integración global. En la inspección realizada sobre la documentación y el código indexados de `main` no se encontró una definición canónica inequívoca de sus contratos o expansiones. Por tanto:

- no se les asigna aquí una expansión inventada;
- no se afirma que estén implementados;
- quedan registrados como interfaces conceptuales pendientes de recuperar desde su fuente original;
- una futura integración deberá declarar propósito, entradas, salidas, invariantes, estado, permisos, errores y pruebas de aceptación.

## 8. Singularidad, universalidad y Potercia

La arquitectura preserva la singularidad de cada órbita. Universalidad no significa uniformidad: una perspectiva singular puede aportar al espacio común sin tener que disolverse ni adoptar una explicación ajena.

La experiencia propia puede ser significativa aun cuando todavía no sea explicable o reproducible. CEUNIA debe distinguir entre experiencia relatada, hipótesis, inferencia y hecho verificado para un propósito, sin invalidar lo que aún no comprende ni certificarlo prematuramente.

Se incorpora el concepto del autor **Potercia = Potencia + Inercia** como hipótesis de diseño: aprovechar dinámicas ya presentes en lugar de tratar toda inercia como oposición. No se presenta como magnitud física validada. Sus métricas y operacionalización quedan pendientes de experimento.

## 9. Invariantes de seguridad y coherencia

1. Ninguna órbita pierde su identidad o autonomía por integrarse.
2. No se transforma una suposición compartida en hecho por repetición.
3. Toda afirmación conserva su nivel epistémico y procedencia.
4. La Gate conserva distinciones según finalidad, permiso y retención.
5. PA recomienda; no autoriza ni ejecuta.
6. El ranking de proveedores no concede permisos.
7. Toda operación externa requiere grant válido, scopes mínimos, presupuesto, confirmación cuando corresponda, idempotencia y correlación.
8. La revocación debe ser durable y efectiva en el plano de ejecución, no solo local a una instancia.
9. La memoria y el CER deben distinguir integridad de contenido de identidad, autoría, verdad y tiempo confiable.
10. No se habilita producción por documentación o por pruebas sintéticas.

## 10. Madurez y próximos hitos

**Madurez de este documento:** especificación conceptual y mapa de integración. No constituye implementación de Gate durable, nuevo transporte MCP, router multi-proveedor conectado ni prueba de termodinámica aplicada.

Orden recomendado:

1. Recuperar definiciones originales de Trifid Loop y QMI.
2. Formalizar esquema de anclaje y estados epistémicos.
3. Diseñar un AnchorStore durable, append-only y con control de acceso.
4. Reconciliar ProviderAdapter y meta-orquestador en un único contrato grant-aware.
5. Integrar MCP Gateway con AdapterRegistry sin permitir que el ranking autorice ejecución.
6. Vincular solicitud, anclaje, PA, autorización, ejecución, resultado y costo en un CER correlacionado.
7. Ejecutar el experimento sintético descrito en el documento complementario.
8. Solo después evaluar un piloto externo de bajo riesgo y con autorización explícita.

## 11. Criterio de aceptación arquitectónica

La arquitectura será considerada implementada únicamente cuando existan código, pruebas automatizadas, persistencia durable, revisión de seguridad y evidencia de operación acorde al nivel declarado. Una especificación, un hash local o una demo sintética no equivalen a integración productiva.

---

**CEUNIA Ω — La fábrica arma el canal. El anclaje hace visible la diferencia. La Gate conserva la distinción. La evolución decide qué hacer con ella.**
