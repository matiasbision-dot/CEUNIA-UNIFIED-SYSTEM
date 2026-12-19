# CEUNIA — Playbook de ejecución: piloto E-Audit y validación Ω15→64

**Versión:** 1.0  
**Fecha:** 19 de diciembre de 2026  
**Rama de publicación:** `docs/aticma-and-execution-playbook-2026-12-19`  
**Estado:** protocolo operativo propuesto; no representa un piloto ejecutado ni resultados experimentales.

## 1. Orden de ejecución

1. Cerrar la verificación técnica del Evolution Audit local.
2. Definir y registrar un caso piloto no sensible antes de observar resultados.
3. Ejecutar baseline y CEUNIA bajo las mismas condiciones.
4. Exportar CER, resumen y evidencias; verificar integridad y límites.
5. Ejecutar Ω15→64 como experimento independiente, sin mezclarlo con la aceptación comercial del E-Audit.
6. Publicar resultados positivos, negativos y no concluyentes con su entorno y commit.

## 2. Puerta técnica del Evolution Audit

La implementación actual de Studio es local: usa almacenamiento del navegador, no tiene backend, autenticación, sincronización ni IA externa. El resumen de auditoría es descriptivo; no mide verdad, causalidad ni calidad global.

### Checklist previo al piloto

- [ ] CI del commit exacto en verde.
- [ ] Prueba manual en Chrome/Android y un navegador de escritorio.
- [ ] Crear observaciones de prueba, incluyendo campos vacíos, duplicados y confianza desconocida.
- [ ] Exportar JSON de eventos y resumen Evolution Audit.
- [ ] Verificar cadena CER después de exportar.
- [ ] Alterar una copia del paquete y confirmar que la verificación detecta la alteración.
- [ ] Confirmar que no se exporta texto sensible en el resumen.
- [ ] Confirmar que la interfaz identifica el almacenamiento como local y no sincronizado.
- [ ] Registrar incidencias, versión, commit, navegador y fecha.

**Criterio de aprobación:** todos los puntos críticos anteriores completados y evidencia adjunta. Un workflow verde no sustituye la prueba funcional en navegador.

## 3. Ficha preregistrada del piloto E-Audit

Completar antes de analizar los datos del cliente.

| Campo | Registro requerido |
|---|---|
| Cliente / unidad | Identificador interno o seudónimo |
| Proceso delimitado | Una tarea concreta y repetible |
| Responsable del cliente | Rol y autorización |
| Objetivo | Resultado observable que se busca mejorar |
| Muestra | Cantidad, período, criterios de inclusión/exclusión |
| Datos permitidos | Solo datos necesarios; excluir sensibles por defecto |
| Baseline | Procedimiento actual, versión y recursos usados |
| Intervención CEUNIA | Pasos exactos, versión y asistencia humana |
| Métrica primaria | Una métrica definida antes de medir |
| Métricas secundarias | Tiempo, retrabajo, omisiones, contradicciones, costo |
| Criterio de aceptación | Umbral acordado antes de ver resultados |
| Riesgos / exclusiones | Casos donde CEUNIA debe abstenerse o escalar |
| Aprobación | Consentimiento, permisos y alcance escrito |

### Diseño comparativo mínimo

- Comparar la misma muestra o muestras emparejadas y equivalentes.
- Mantener constantes las instrucciones, el contexto y los recursos, salvo la intervención que se evalúa.
- Separar resultados automáticos de revisión humana.
- Registrar todos los casos, incluidos fallos, abstenciones y salidas no válidas.
- Cuando sea viable, usar evaluación ciega de una muestra por una persona que no conozca qué método produjo cada salida.
- No cambiar la métrica primaria ni el umbral después de ver los resultados.

### Informe final obligatorio

1. Pregunta y alcance.
2. Datos y criterios de selección.
3. Baseline y versión CEUNIA.
4. Métricas y resultados, con denominadores.
5. Errores, abstenciones y casos adversos.
6. Tiempo y costo humano/tecnológico.
7. Evidencia CER y método de verificación.
8. Limitaciones, incertidumbre y decisión del cliente.
9. Qué se puede afirmar y qué no.

## 4. Protocolo experimental Ω15→64

### Hipótesis

La secuencia propuesta 3, 6, 9, 15, 24, 39, 63 y la lectura dual de estados consecutivos podrían aportar señal predictiva en ciertos procesos. La identidad aritmética de la recurrencia no demuestra capacidad predictiva. El valor 15 y los 64 clústeres son hipótesis de diseño que deben evaluarse frente a alternativas simples.

### Modelos a comparar

- Persistencia: siguiente valor = último valor observado.
- Extrapolación lineal: siguiente valor = último + último incremento.
- Media móvil y, cuando corresponda, baseline estacional ingenuo.
- Operador temporal CEUNIA Ω15→64, exactamente como esté implementado en el commit probado.

### Diseño sin fuga de información

- [ ] Definir variable, unidad, frecuencia y fuente de datos.
- [ ] Separar series/dominios de entrenamiento, validación y prueba final por tiempo.
- [ ] Usar evaluación de origen rodante (rolling-origin); cada predicción usa solo pasado disponible.
- [ ] Fijar hiperparámetros y transformaciones usando entrenamiento/validación, nunca el conjunto final.
- [ ] Comparar todos los modelos sobre los mismos puntos de predicción.
- [ ] Probar series sintéticas conocidas y series reales independientes.
- [ ] Incluir tendencias, ruido, cambios de régimen, estacionalidad y series constantes.
- [ ] Repetir con múltiples semillas cuando exista aleatoriedad.
- [ ] Registrar fallos, predicciones extremas y casos donde el baseline gana.

### Métricas

Reportar MAE y RMSE; agregar MASE o una métrica escalada apropiada cuando las series lo permitan. Informar tamaño de muestra, distribución de errores y diferencias pareadas frente a cada baseline. Si se estiman intervalos de confianza, describir el método y la unidad de remuestreo.

### Regla de interpretación

- Si Ω15→64 no supera baselines en prueba independiente, registrar resultado negativo y conservarlo.
- Si mejora en algunos dominios, delimitar esos dominios y probar replicación externa.
- No generalizar desde la secuencia canónica ni desde datos sintéticos creados para favorecer la hipótesis.
- No interpretar diferencias entre estados como tiempo físico salvo que las entradas sean marcas temporales con unidades compatibles.
- Los 64 clústeres solo entran en el modelo si su definición, asignación y función se fijan antes de la prueba.

## 5. Registro CER mínimo de cada ejecución

Cada ejecución debe conservar:

- identificador de experimento y versión de esquema;
- commit SHA y versión de dependencias;
- fecha UTC y entorno;
- referencia o hash de datos, sin exponer datos personales;
- configuración, semilla y método;
- predicciones, resultados observados y métricas;
- baseline y comparación;
- aprobación humana cuando corresponda;
- errores, límites y decisión final.

El hash acredita integridad del contenido dentro de la cadena; por sí solo no prueba autoría, identidad, veracidad ni fecha confiable. Para esos atributos hacen falta mecanismos independientes.

## 6. Estado de ejecución y límites

Este documento es un protocolo, no un reporte de ejecución. Al incorporarlo a la rama de publicación:

| Actividad | Estado |
|---|---|
| Protocolo de piloto E-Audit | Documentado; no ejecutado con cliente |
| Prueba funcional en navegadores y dispositivos | Pendiente de evidencia reproducible |
| Persistencia CER durable en servidor | No acreditada; no cargar datos confidenciales |
| Exportación y verificación de paquete CER | Requiere prueba funcional sobre el commit exacto |
| Benchmark Ω15→64 independiente | No ejecutado por este playbook |
| Comparación contra baselines | Pendiente de preregistro, datos y ejecución |
| Resultados de cliente o validación externa | Ninguno afirmado por este documento |

Los resultados históricos de CI de una rama anterior no se transfieren a esta publicación ni prueban que el protocolo se haya ejecutado. Antes de un piloto, repetir las pruebas en el HEAD vigente y adjuntar evidencia.

## 7. Regla de publicación

No publicar como validado, conectado, productivo, superior o comercialmente probado aquello que no tenga evidencia directa y reproducible. Mantener los resultados negativos en el registro de aprendizaje. El avance se mide por capacidades verificadas, no por cantidad de módulos o PR abiertos.
