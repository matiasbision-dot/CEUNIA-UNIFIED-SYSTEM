# TERRITORIAL Ω1: escenario poblado y comparación descriptiva

El módulo territorial_scenario genera 20 agentes sintéticos, dos comunidades lógicas, tres territorios y cinco clases de actividad. Usa semilla fija y 100 propuestas por defecto.

Compara dos políticas sobre las mismas propuestas:
- Baseline: aplica únicamente permisos, umbral de riesgo y capacidad territorial.
- Punto Albedrío Ω1: aplica esas restricciones y añade revisión por confianza e intereses, pudiendo recomendar cooperación o espera.

La comparación es descriptiva. No mide calidad objetiva, no demuestra que una política sea superior y no representa conducta humana. Las reglas de baseline y PA difieren deliberadamente; una evaluación causal requiere definir un criterio externo de resultado correcto, contrabalancear escenarios y analizar falsos positivos/negativos.

Ejecución:
```bash
python -m unittest discover -s tests -p 'test_territorial_scenario.py' -v
python -m ceunia.territorial_scenario
```
