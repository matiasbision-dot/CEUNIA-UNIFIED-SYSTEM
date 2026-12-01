# CEUNIA Ω10 — Protocolo experimental de coevolución

**Versión:** 1.0  
**Estado:** protocolo y validador implementados; no hay resultados de piloto humano ni evidencia de campo generados por este documento.

## 1. Pregunta experimental
En una tarea acotada, repetible y de bajo riesgo, ¿qué diferencias observables aparecen entre cuatro condiciones: humano solo, IA sola, humano + IA, y humano + IA + entorno instrumentado?

La pregunta se refiere a resultados de tarea y colaboración. No mide ni presupone conciencia subjetiva.

## 2. Diseño de cuatro condiciones
1. **HUMAN_ONLY:** la persona realiza la tarea con las herramientas habituales declaradas.
2. **AI_ONLY:** el sistema de IA realiza la misma tarea con idénticas instrucciones, datos y límites.
3. **HUMAN_AI:** persona e IA colaboran con roles e intercambio definidos.
4. **HUMAN_AI_ENVIRONMENT:** persona e IA colaboran con el entorno instrumentado y delimitado, registrando versión y señales ambientales relevantes.

Cada bloque corresponde a una misma instancia o tarea comparable ejecutada en las cuatro condiciones. Orden de condiciones aleatorizado dentro del bloque y guardado en el registro. Si la tarea no permite equivalencia o aleatorización, el protocolo debe declarar el diseño alternativo y sus límites antes de observar resultados.

## 3. Prerregistro obligatorio
Antes de recolectar datos se fija: identificador y versión del protocolo; definición de tarea; métrica primaria y dirección; métricas secundarias; tamaño mínimo; reglas de exclusión; método de asignación; configuración/versiones; análisis; límites de parada; plan de privacidad; consentimiento; hashes de dataset y código disponibles. Cambios posteriores generan una nueva versión, sin sobrescribir el registro original.

## 4. Métricas
- **Primaria:** tiempo de finalización o tasa de resolución, elegida antes de la prueba.
- **Calidad:** exactitud, completitud y errores según rúbrica ciega cuando sea posible.
- **Colaboración:** tiempo de coordinación, correcciones, desacuerdos resueltos y carga percibida voluntariamente informada.
- **Entorno:** latencia, disponibilidad, fallos de herramientas y eventos de contexto definidos previamente.
- **Coste:** coste operativo medido, sin inferir disposición a pagar o rentabilidad.
- **Seguridad/control:** incidentes, intervenciones humanas, detenciones, reversión y cumplimiento de permisos.

No combinar estas dimensiones en un único puntaje. Publicar distribución, datos faltantes, dispersión e intervalos, no solo promedios.

## 5. Muestra y análisis
El validador exige al menos 30 bloques emparejados como umbral técnico inicial, no como garantía de potencia estadística. Los cuatro brazos comparten cada bloque. Se calculan medias y diferencias emparejadas frente a HUMAN_ONLY con intervalos normales aproximados del 95%. Son descriptivos: un análisis confirmatorio deberá justificar potencia, multiplicidad, supuestos, exclusiones y método inferencial por adelantado.

## 6. Dos pistas que no se mezclan
- **Pista sintética/sandbox:** permite depurar el protocolo y el software. No equivale a intervención humana real ni demuestra transferencia al mundo real.
- **Piloto humano controlado:** requiere consentimiento previo, específico y revocable, revisión ética apropiada al contexto, minimización de datos, protocolo de incidentes y responsables identificados. No incluir datos sensibles o identificadores directos si no son imprescindibles.

## 7. Criterios de parada
Detener ante retiro del consentimiento, riesgo no previsto, incidente de seguridad, filtración de datos, integridad comprometida, desviación material del protocolo o necesidad de una acción fuera de permisos.

## 8. Criterios de interpretación
- Resultado favorable: hipótesis apoyada dentro del contexto y protocolo; requiere replicación independiente.
- Resultado nulo: conservar y publicar; no ocultar ni reinterpretar.
- Resultado negativo: analizar causas y preservar el registro; no ajustar retrospectivamente el criterio primario.
- Datos insuficientes o desviación: declarar inconcluso.
- Ningún resultado cambia niveles de autonomía, permisos o despliegues. Toda modificación requiere revisión humana separada.

## 9. Implementación
`ceunia/omega10.py` valida el prerregistro, la equivalencia de cuatro condiciones, consentimiento, bloques emparejados, métricas finitas y hashes. Devuelve resúmenes descriptivos y diferencias pareadas. No ejecuta tareas, no asigna participantes, no recopila datos personales y no autoriza acciones.

## 10. Registro y trazabilidad
Preservar protocolo versionado, código, configuración, asignación, datasets minimizados, hashes SHA-256, resultados completos, exclusiones, eventos, desviaciones, revisión independiente y decisiones de Punto Albedrío. Un hash identifica contenido, no acredita su verdad ni su procedencia por sí solo.


## Apéndice A — ensayo sintético de instrumentación Ω10

`experiments/ceunia_omega10_paired_protocol.py` añade una pista de simulación reproducible con cuatro proxies emparejados: humano simulado, IA simulada, combinación humano–IA simulada y combinación con señal ambiental simulada. En la configuración predeterminada usa 20 semillas × 500 tareas. Calcula log-loss, Brier, exactitud y diferencias emparejadas con intervalos aproximados. Su etiqueta obligatoria es `SYNTHETIC_ONLY_NOT_HUMAN_EVIDENCE`. La señal ambiental está incorporada al generador; el ensayo solo prueba la instrumentación y no valida el protocolo con personas, ni demuestra superioridad real, causalidad o conciencia. El informe se conserva como artefacto separado en CI.
