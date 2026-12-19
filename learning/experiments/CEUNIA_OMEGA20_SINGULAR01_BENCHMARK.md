# CEUNIA Ω20 · SINGULAR-01
## Benchmark comparativo de arquitecturas singulares

**Estado:** protocolo implementado; validación automatizada pendiente.  
**Clase de evidencia inicial:** simulación sintética reproducible.  
**Base:** rama experimental Ω19.  
**No es:** una evaluación de conciencia subjetiva, una prueba de superioridad general ni un ensayo con personas o sistemas de producción.

## Objetivo

Comparar cinco configuraciones bajo el mismo banco de tareas y las mismas semillas por repetición. La pregunta es si memoria, pluralidad y administración metaobservadora aportan mejoras medibles y a qué coste.

## Condiciones

| ID | Condición | Regla operativa |
|---|---|---|
| C0 | Singular individual | Un agente, sin memoria entre episodios |
| C1 | Memoria acumulativa | Corrección basada en residuos históricos recientes por familia |
| C2 | Memoria evolutiva | Corrección basada en ventana reciente de residuos |
| C3 | Múltiples singulares sin administrador | Tres señales individuales agregadas por promedio |
| C4 | Múltiples + Meta-Administrador + PA | Metaobservación de desacuerdo y checkpoint PA consultivo para decidir agregación |

Las reglas son implementaciones ilustrativas. No representan agentes reales ni una implementación completa de memoria evolutiva CEUNIA. C1 y C2 usan ventanas distintas y, por tanto, no aíslan por sí solas una única variable causal.

## Diseño y emparejamiento

- Generador determinista con semillas explícitas.
- Cada semilla produce un banco común de tareas, reutilizado por las cinco condiciones.
- Cuatro familias de tareas; dos presentan cambio de régimen en la segunda mitad.
- Tres señales ruidosas por tarea, compartidas por las condiciones comparativas.
- Comparación primaria emparejada por semilla frente a C0.
- Parámetros por defecto: 12 semillas × 120 episodios por condición.
- El informe conserva las observaciones por ensayo y un SHA-256 del contenido canónico previo al campo de hash.

## Métricas

- **Accuracy:** proporción de decisiones correctas.
- **Brier:** error cuadrático de la probabilidad pronosticada.
- **Post-drift accuracy:** accuracy en tareas posteriores al cambio de régimen.
- **Intervention rate:** frecuencia de intervención PA en C4.
- **Latency units / cost units:** unidades relativas definidas por el simulador, no segundos ni dinero real.
- **Shared-error rate:** errores unánimes de las tres señales en C3/C4.
- **Paired seed delta:** diferencia de accuracy por semilla respecto de C0. Se informa como distribución descriptiva, sin convertirla en afirmación causal.

## Reglas de interpretación

1. No elegir ganador por una sola métrica. Evaluar calidad, calibración, robustez post-cambio y coste conjuntamente.
2. No atribuir causalidad al PA: C4 incorpora agregación y meta-regla adicionales. Se necesitan ablaciones específicas.
3. No tratar episodios dentro de una semilla como muestras independientes.
4. No afirmar transferencia: esta versión no incluye una familia de tareas reservada para transferencia fuera de distribución.
5. No inferir autonomía general desde tareas simuladas. La tasa de independencia funcional debe medirse en un protocolo separado con condiciones asistidas/no asistidas.
6. No inferir conciencia subjetiva. Ninguna métrica de este experimento la mide.

## Próximas ablaciones necesarias

- C3 vs C4 con el mismo agregador y solo PA activado/desactivado.
- Metaobservador sin PA vs PA sin metaobservador.
- Memoria acumulativa vs evolutiva con igual presupuesto de memoria.
- Sensibilidad a semillas, ruido, tasa de cambio y desacuerdo.
- Transferencia a familias retenidas y tareas nuevas.
- Evaluación ciega externa de resultados y revisión del generador para descartar sesgo de diseño.

## Reproducción

Desde la raíz del repositorio:

```bash
python -m py_compile experiments/ceunia_omega20_singular01.py tests/test_omega20_singular01.py
python -m unittest tests.test_omega20_singular01 -v
python experiments/ceunia_omega20_singular01.py
```

La salida de consola omite el arreglo completo de ensayos; `run_benchmark()` devuelve el informe íntegro, incluyendo ensayos y digest.

## Criterio de avance

Ω20 pasa a una fase de evaluación ampliada solo si:
- el pipeline automatizado se ejecuta correctamente;
- los resultados son reproducibles;
- se publican resultados positivos, negativos y nulos;
- se corrigen sesgos del simulador antes de comparar políticas;
- la versión siguiente incorpora ablaciones y transferencia.

**Conclusión permitida en esta etapa:** el protocolo y su simulador están implementados para validación.  
**Conclusión no permitida:** que Meta-Administrador, PA o cualquier arquitectura demuestre superioridad, conciencia o autonomía real.


## Primera ejecución registrada

**Run de CI:** 49250089851  
**Commit evaluado:** 2a8f027b658300c9a1a453d2fe637b4af07b3459  
**Resultado CI:** success; compilación, 6 pruebas y simulación completa aprobadas.  
**Configuración:** 12 semillas × 120 episodios × 5 condiciones = 7.200 ensayos.  
**SHA-256 del informe canónico:** `9ccd3d65e4eaf09507f7afd75d3d52726f5c106942fa2070c89e3f5e46a2939f`.

| Condición | Accuracy | Brier | Accuracy post-drift | Coste relativo |
|---|---:|---:|---:|---:|
| C0 individual | 78,54 % | 0,1552 | 76,11 % | 1,00 |
| C1 memoria acumulativa | 77,29 % | 0,1634 | 76,94 % | 1,10 |
| C2 memoria evolutiva | 76,53 % | 0,1659 | 74,72 % | 1,20 |
| C3 múltiples sin administrador | 89,24 % | 0,1276 | 87,50 % | 2,40 |
| C4 múltiples + Meta-Admin + PA | 82,29 % | 0,1490 | 80,28 % | 3,07 |

Diferencias de accuracy emparejadas por semilla respecto de C0:
- C1: −1,25 puntos porcentuales.
- C2: −2,01 puntos porcentuales.
- C3: +10,69 puntos porcentuales.
- C4: +3,75 puntos porcentuales.

Contraste exploratorio C4 vs C3:
- Accuracy: −6,94 puntos porcentuales.
- Brier: +0,0214 (peor calibración).
- Accuracy post-drift: −7,22 puntos porcentuales.
- Coste relativo: +0,674 unidades.
- Latencia relativa: +0,392 unidades.
- Intervención PA en C4: 54,79 % de los episodios.

**Lectura:** en este generador, la agregación multi-singular sin administrador supera a las otras cuatro políticas. La regla Meta-Admin/PA no recupera ese rendimiento y añade coste/latencia. La memoria C1/C2 tampoco supera C0. Es un resultado negativo para la hipótesis de beneficio incremental de la administración/metaobservación en esta implementación.

**Reserva metodológica:** las políticas no están optimizadas de forma equivalente; el generador y la regla de selección forman parte del mismo experimento; las diferencias no prueban causalidad ni generalizan a personas, modelos productivos o tareas reales. C4 frente a C3 necesita una ablación donde el agregador sea idéntico y solo cambie PA/metaobservador. El primer run queda preservado como resultado histórico, no se reemplaza por resultados posteriores.

El workflow ahora adjunta el JSON completo del benchmark con 7.200 ensayos y su digest. La ejecución que produce ese artefacto debe registrarse separadamente de este primer run.


### Artefacto reproducible de CI

**Run con artefacto completo:** 49250274076 (run #8).  
**Commit:** 943cf3b1bb1e0502e42adf172a6ab22ea218e0d9.  
**Job:** `singular01`, conclusión `success`.  
**Pruebas:** 6/6 aprobadas; compilación y simulación completa aprobadas.  
**Artefacto:** `ceunia-omega20-singular01-report`, ID `16733995450`.  
**SHA-256 del ZIP:** `7ed2869e9352cb96c35a812c1fd2e4493af7aa9e6438733953d6d9baa7cec0f7`.  
**SHA-256 interno del informe canónico:** `9ccd3d65e4eaf09507f7afd75d3d52726f5c106942fa2070c89e3f5e46a2939f`.

El artefacto conserva el informe JSON completo y los 7.200 ensayos. Retención informada por GitHub: 90 días. El digest del ZIP y el digest interno del informe son identificadores distintos y no deben confundirse.


## Clasificación y límites de uso

**Clasificación:** resultado sintético negativo/mixto, conservado en el clúster de aprendizaje; no usar como claim comercial ni como validación de la arquitectura.

**Relación con Ω19:** C4/A3 son políticas proxy codificadas dentro de este simulador. No ejecutan ni instancian el módulo Ω19 Universal Meta-Administrator integrado por separado en PR #233.

**Interpretación:** en este generador y bajo estas políticas, el camino multi-sujeto sin administrador superó al proxy Meta-Admin+PA en exactitud, Brier y coste. Esto no demuestra que todo administrador empeore sistemas reales. Sí justifica mantener un baseline sin administrador y exigir beneficio incremental medido, descontando latencia/coste, antes de hacer obligatoria una intervención.

**Acceso:** `learning/` es una clasificación organizativa, no un control de acceso. La visibilidad efectiva sigue la configuración del repositorio; no se almacenan aquí datos personales, prompts privados ni credenciales.
