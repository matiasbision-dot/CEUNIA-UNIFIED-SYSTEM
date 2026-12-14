# CEUNIA Ω20.1 · Ablación de agregación y Punto Albedrío

**Estado:** implementación y pruebas añadidas; ejecución CI pendiente.  
**Evidencia:** simulación sintética emparejada.

## Pregunta
El primer SINGULAR-01 mostró C3 (agregación sin administrador) por encima de C4 (administrador + PA). Ω20.1 separa las reglas para saber si la pérdida aparece por agregar, por activar PA o por la selección basada en historial.

## Brazos
- A0: promedio de las tres señales en todos los episodios.
- A1: voto mayoritario expresado como fracción de votos.
- A2: promedio de señales solo cuando existe desacuerdo; en acuerdo, se conserva la señal líder. PA registra el checkpoint.
- A3: ante desacuerdo, compara el error absoluto histórico del líder y del conjunto por familia; elige el conjunto solo si su error histórico es menor o igual. En acuerdo, conserva el líder.

A2 y A3 activan el checkpoint solo ante desacuerdo. El checkpoint es consultivo; no existe autorización de ejecución.

## Métricas
Accuracy, Brier, accuracy post-drift, tasa de intervención PA y diferencias emparejadas por semilla frente a A0.

## Diseño
12 semillas × 120 episodios por defecto, banco de tareas emparejado con Ω20. Las políticas se prueban sobre las mismas señales por semilla. El benchmark no representa participantes reales.

## Interpretación
- A0 vs A2 estima el cambio descriptivo asociado a la regla de activación por desacuerdo.
- A2 vs A3 estima el cambio descriptivo asociado a incorporar selección histórica.
- A0 vs A1 contrasta promedio probabilístico y voto mayoritario.
- Ninguna diferencia aislada es una prueba causal general: las reglas difieren en más de una dimensión y el generador es sintético.

## Reproducción
```bash
python -m unittest tests.test_omega20_1_pa_ablation -v
python experiments/ceunia_omega20_1_pa_ablation.py
```

No mide conciencia subjetiva, autonomía general ni transferencia a tareas reales.
