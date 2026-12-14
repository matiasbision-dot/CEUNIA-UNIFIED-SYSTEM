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
