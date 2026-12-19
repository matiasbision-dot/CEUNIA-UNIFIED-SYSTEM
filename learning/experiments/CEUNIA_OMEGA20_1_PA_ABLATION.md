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


## Primera ejecución CI de Ω20.1

**Run:** 49250762649 (run #20), conclusión success.  
**Commit:** 87542e806fdf0a5c89a6b219e9d8a6c01a52d55c.  
**Pruebas:** 6/6 aprobadas para Ω20.1; también se aprobaron las 6 pruebas Ω20 y el benchmark base.  
**Muestra:** 12 semillas × 120 episodios por brazo.

| Brazo | Accuracy | Brier | Post-drift | Intervención PA |
|---|---:|---:|---:|---:|
| A0 promedio de conjunto | 89,24 % | 0,1276 | 87,50 % | 0 % |
| A1 voto mayoritario | 85,83 % | 0,1149 | 83,61 % | 0 % |
| A2 promedio solo ante desacuerdo | 89,24 % | 0,1327 | 87,50 % | 54,79 % |
| A3 selección histórica + PA | 82,29 % | 0,1490 | 80,28 % | 54,79 % |

Deltas emparejados de accuracy frente a A0:
- A1: −3,40 puntos porcentuales.
- A2: 0,00 puntos porcentuales.
- A3: −6,94 puntos porcentuales.

**Lectura técnica:**
- A2 conserva el mismo accuracy de A0, pero empeora Brier y activa PA en más de la mitad de los episodios. En este escenario no aparece una mejora de accuracy que compense el coste de intervención.
- A3 pierde 6,94 puntos frente a A0. La regla de selección histórica es el principal candidato a rediseño.
- A1 reduce accuracy, aunque presenta Brier menor. Esto muestra por qué no conviene elegir arquitectura con una única métrica.
- El resultado no demuestra que PA sea perjudicial en general; solo que estas reglas concretas no mejoran este generador.

**Digest interno del informe:** `5c3236f54985e7e7d3ebdfae7671694013fb22e76e3e688d27e8932875569c56`.  
**Artefacto:** `ceunia-omega20-1-pa-ablation-report`, ID `16733671353`, SHA-256 ZIP `4dfd36729e100778e11abff7e506e63dc31b3992a37301f3540b540d1ce7c774`.  
**Artefacto base Ω20:** ID `16733252502`, SHA-256 ZIP `2cd50a92eb466cc2296febfe185e6d9a1494124b42a9cc66fd53da9e24454558`.

### Incidencia técnica preservada
El run #18 falló al ejecutar el script directamente porque el import `experiments.*` no estaba disponible en ese modo de ejecución. Se añadió fallback de import local y el run #20 completó todas las pruebas, ambas simulaciones y las dos cargas de artefactos. El fallo original queda registrado como incidencia de empaquetado, no como resultado del benchmark.


## Clasificación y límites de uso

**Clasificación:** resultado sintético negativo/mixto, conservado en el clúster de aprendizaje; no usar como claim comercial ni como validación de la arquitectura.

**Relación con Ω19:** C4/A3 son políticas proxy codificadas dentro de este simulador. No ejecutan ni instancian el módulo Ω19 Universal Meta-Administrator integrado por separado en PR #233.

**Interpretación:** en este generador y bajo estas políticas, el camino multi-sujeto sin administrador superó al proxy Meta-Admin+PA en exactitud, Brier y coste. Esto no demuestra que todo administrador empeore sistemas reales. Sí justifica mantener un baseline sin administrador y exigir beneficio incremental medido, descontando latencia/coste, antes de hacer obligatoria una intervención.

**Acceso:** `learning/` es una clasificación organizativa, no un control de acceso. La visibilidad efectiva sigue la configuración del repositorio; no se almacenan aquí datos personales, prompts privados ni credenciales.
