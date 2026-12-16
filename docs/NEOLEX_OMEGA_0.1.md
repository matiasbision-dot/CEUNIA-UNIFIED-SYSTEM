# NEOLEX Ω 0.1 | Motor de descubrimiento léxico

**Estado:** núcleo experimental implementado en rama de desarrollo; pendiente de revisión y CI.
**Propósito:** detectar posibles vacíos léxicos en un inventario local, registrar propuestas terminológicas y explorar las posibilidades que una denominación podría habilitar.

## Alcance implementado
- Normalización Unicode y comparación exacta con un lexicón local.
- Detección conservadora de posibles vacíos léxicos.
- Registro de términos propuestos con definición, formación, contexto, relaciones y posibilidades declaradas.
- Identificadores y huellas SHA-256 deterministas del contenido.
- Indicadores descriptivos de potencial generativo.
- Estados explícitos: experimental, documented_usage, under_review, accepted.

## Límites epistemológicos
- "No encontrado en el lexicón local" no significa "inédito en español" ni "inexistente".
- La comparación inicial es exacta, no semántica ni contextual.
- La generación de candidatos requiere revisión humana y búsqueda en corpus, diccionarios y literatura.
- El número de posibilidades declaradas no mide causalidad, utilidad ni adopción.
- El hash permite detectar cambios en el contenido registrado; no demuestra autoría, verdad ni prioridad histórica.
- La aceptación lexicográfica es una decisión externa, no un estado que el motor pueda concederse a sí mismo.

## Próximas integraciones
1. Conectar el registro a MetaCode/CER para conservar procedencia y versiones.
2. Incorporar búsquedas externas en corpus y diccionarios con referencias fechadas.
3. Añadir comparación semántica asistida con evaluación humana.
4. Ejecutar pruebas de comprensión con participantes y medir consistencia interpretativa.
5. Medir si la introducción de una palabra mejora la detección, comunicación o desarrollo de una posibilidad frente a una condición de comparación.

## Uso
```python
from ceunia.neolex import detect_lexical_gaps, propose_candidate

gaps = detect_lexical_gaps(
    [{"phenomenon_id": "n1", "description": "Relación emergente",
      "context": "CEUNIA", "labels": ["relación emergente"]}],
    known_terms=["memoria viva", "metaobservación"],
)

candidate = propose_candidate(
    term="Neolexia",
    definition="Exploración y generación de nuevas unidades léxicas",
    formation="neo- + lexía",
    context="Motor de descubrimiento léxico CEUNIA",
    possibilities=["detectar nuevos fenómenos", "formular nuevas preguntas"],
)
```
