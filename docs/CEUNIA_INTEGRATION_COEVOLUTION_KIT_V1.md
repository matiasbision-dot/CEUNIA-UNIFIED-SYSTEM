# CEUNIA Integration & Coevolution Kit v1.0
**Estado:** paquete de incorporación propuesto, listo para revisión técnica y selección de piloto.  
**Ámbito:** CEUNIA. ONECLICK permanece como línea separada y no se presume incluido.  
**Regla:** una capacidad solo se anuncia como implementada cuando existe código identificable y una prueba reproducible; una prueba CI no equivale a producción ni a validación externa.

## 1. Propuesta en una frase
CEUNIA ayuda a equipos humanos y sistemas de IA a coordinar tareas, evaluar resultados y conservar evidencia de decisiones, con permisos explícitos, supervisión humana y métricas comparables.

## 2. Qué puede evaluarse hoy
| Capacidad | Estado que puede sostenerse | Evidencia / límite |
|---|---|---|
| Registro y validación CER | Implementación en repositorio + pruebas CI | Esquema y validador; la prueba acredita los casos cubiertos, no una auditoría externa. |
| Evaluación de observaciones métricas | Evaluador experimental + pruebas | Cálculos explícitos; UNKNOWN no se convierte en cero y no hay índice compuesto. |
| NETAMETA / asignación de roles | Especificación y componentes lógicos | No equivale por sí solo a workers autónomos ni a runtime multiagente productivo. |
| Adaptadores e interoperabilidad | Adaptadores y contratos sujetos a sus pruebas individuales | Cada proveedor requiere verificación de conexión, permisos, errores y límites en su entorno. |
| Studio / Evolution Audit | Aplicación y pruebas de interfaz | La demo no demuestra uso sostenido ni resultados de clientes. |
| Coevolución con terceros | Marco de integración propuesto | No implica alianzas, contratos ni despliegues existentes. |

## 3. Primer piloto recomendado
**Caso:** equipo de una pyme o comercio que recibe solicitudes por canales digitales y debe clasificarlas, asignarlas y darles seguimiento.

**Alcance mínimo de 2 semanas:**
1. Elegir un único flujo y un responsable humano.
2. Tomar una muestra histórica anonimizada o datos sintéticos; no conectar cuentas productivas en la primera etapa.
3. Medir línea base: tiempo de ciclo, tasa de resolución, retrabajo, errores de clasificación y carga manual.
4. Ejecutar CEUNIA en modo sombra: recomienda clasificación y siguiente paso, sin ejecutar acciones externas.
5. Revisar cada recomendación con una persona; registrar aceptación, rechazo, motivo y resultado.
6. Comparar contra la línea base y emitir informe con datos, límites y decisión de continuar o detener.

**Criterio de éxito acordado antes del piloto:** mejora demostrable en al menos una métrica primaria, sin deterioro material en errores, privacidad, seguridad ni control humano. Los umbrales los acuerdan las partes antes de medir; no se inventan después.

## 4. Contrato de integración
Antes de conectar cualquier sistema, acordar por escrito:
- participantes, responsable y objetivo;
- tareas permitidas y explícitamente prohibidas;
- datos, finalidad, retención, acceso y eliminación;
- credenciales mínimas, entorno de prueba y mecanismo de revocación;
- punto de aprobación humana y acciones que nunca se ejecutan automáticamente;
- métricas, línea base, ventana de medición y tratamiento de datos faltantes;
- propiedad intelectual, atribución, licencias, costes y distribución de beneficios;
- incidentes, soporte, portabilidad, salida y cierre.

## 5. Arquitectura de referencia
**Entrada controlada → contrato de tarea → asignación NETAMETA → recomendación / simulación → Punto Albedrío → aprobación humana → ejecución limitada → verificación → evento CER → evaluación métrica → aprendizaje.**

El Punto Albedrío es una barrera de observación y decisión consultiva. No amplía permisos ni sustituye la autorización humana.

## 6. Métricas mínimas
- Eficacia: proporción de tareas que alcanzan el resultado acordado.
- Eficiencia: tiempo y recursos por tarea resuelta.
- Calidad: error, retrabajo y tasa de corrección humana.
- Potercia: capacidad efectiva de producir el resultado bajo las condiciones definidas por el experimento.
- Metapotercia: capacidad de observar y ajustar la asignación de recursos y estrategia.
- Rumbo: cumplimiento del objetivo, restricciones y permisos acordados.
- Riesgo: incidentes, exposición de datos y acciones fuera de alcance.
- Reciprocidad: valor y costes asumidos por cada participante.

No agregar estas magnitudes en un único puntaje sin escalas comparables, ponderaciones justificadas y validación.

## 7. Niveles de integración
- **I0 Descubrimiento:** conversación y evaluación de encaje.
- **I1 Documentación:** intercambio de contratos, ejemplos y pruebas.
- **I2 Solo lectura:** conector limitado a datos autorizados.
- **I3 Supervisado:** recomendaciones revisadas por humanos.
- **I4 Orquestación acotada:** acciones de bajo riesgo, con autorización y límites explícitos.
- **I5 Coevolución sostenida:** revisiones periódicas, métricas compartidas y salida portable.

No declarar un nivel alcanzado por una presentación o una intención; exigir evidencia del nivel.

## 8. Qué se solicita al socio piloto
Un responsable operativo, un problema concreto, una muestra de datos autorizada, una persona que revise recomendaciones y disponibilidad para medir antes/después. CEUNIA aporta diseño del flujo, configuración de prueba, registro de evidencia y análisis de resultados, sujeto a capacidades técnicas verificadas y permisos disponibles.

## 9. Entregables del piloto
1. Ficha de alcance y permisos.
2. Línea base y protocolo de medición.
3. Registro CER de recomendaciones, aprobaciones y resultados.
4. Informe comparativo y riesgos observados.
5. Decisión conjunta: detener, iterar o ampliar.

## 10. Mensaje de invitación
**Buscamos un equipo piloto que quiera resolver un proceso concreto junto con CEUNIA.** No proponemos sustituir personas ni pedir acceso irrestricto: empezamos en modo sombra, medimos el resultado y solo ampliamos la integración si la evidencia y ambas partes lo justifican.

---
**Límite de afirmaciones:** este kit describe un método de colaboración y capacidades del repositorio que deben verificarse por componente. No acredita certificación, alianza comercial, cumplimiento normativo, runtime autónomo productivo ni resultados de clientes.
