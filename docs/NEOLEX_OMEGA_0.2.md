# NEOLEX Ω 0.2 | Motor de descubrimiento léxico auditable

**Estado:** propuesta de actualización en rama aislada; pendiente de CI y revisión.  
**Compatibilidad:** nueva versión de esquema `NEOLEX-OMEGA-0.2`; no debe interpretarse como migración automática de registros v0.1.

## Propósito

Detectar posibles vacíos léxicos en un inventario local, registrar propuestas terminológicas y conservar evidencia de cambios de estado. El motor no determina por sí mismo que una palabra sea inédita, aceptada por un diccionario o causalmente generativa.

## Cambios respecto de v0.1

1. **Validación estricta de tipos:** evita convertir valores `None`, números u objetos en textos aparentemente válidos.
2. **Estado respaldado por evidencia:** los estados distintos de `experimental` requieren una referencia, fuente, revisor y fecha de revisión.
3. **Hash del registro completo:** incluye estado, fecha, evidencia de estado, identificador y contenido. Cambiar el estado o su evidencia cambia la huella.
4. **Identidad estable separada:** `candidate_id` identifica el contenido conceptual y no cambia solo por cambiar el estado o la fecha.
5. **Salida JSON explícita:** secuencias y evidencia se convierten a estructuras JSON listas para serializar.
6. **Límites semánticos conservados:** la comparación sigue siendo exacta contra un lexicón local, no una búsqueda de corpus ni una prueba de novedad histórica.

## Estados

- `experimental`: propuesta sin evidencia de uso externa registrada.
- `documented_usage`: existe evidencia referenciada de uso documentado.
- `under_review`: una revisión está registrada y referenciada.
- `accepted_external`: existe una decisión externa referenciada. El motor conserva el registro, pero no valida la autoridad de la fuente ni se concede aceptación a sí mismo.

Para los tres estados no experimentales se requiere `status_evidence` con:

- `source`: fuente o entidad que respalda el estado;
- `reviewer`: persona o entidad revisora identificada;
- `reviewed_at_utc`: fecha ISO-8601 con zona horaria;
- `reference`: identificador o enlace de evidencia.

## Límites epistemológicos y criptográficos

- "No encontrado en el lexicón local" no significa "inédito en español" ni "inexistente".
- La comparación inicial es exacta, no semántica ni contextual.
- El número de posibilidades declaradas no mide causalidad, utilidad, comprensión ni adopción.
- SHA-256 permite detectar cambios en el contenido incluido en la huella; no demuestra autoría, identidad, verdad ni fecha confiable.
- La marca temporal es declarada por el entorno que crea el registro, no un sello de tiempo externo confiable.
- La evidencia externa se referencia, no se autentica automáticamente.

## Pruebas incluidas

- Normalización Unicode y coincidencia local exacta.
- Rechazo de campos nulos o de tipos incorrectos.
- Detección de IDs duplicados.
- Diferencia entre identidad estable y hash completo del registro.
- Evidencia obligatoria para estados no experimentales.
- Conversión a estructura JSON.
- Métricas descriptivas sin puntuación de validez científica.

## Uso

```python
from ceunia.neolex import detect_lexical_gaps, propose_candidate

gaps = detect_lexical_gaps(
    [{
        "phenomenon_id": "n1",
        "description": "Relación emergente",
        "context": "CEUNIA",
        "labels": ["relación emergente"],
    }],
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

## Siguiente etapa

1. Migración explícita y validada de registros v0.1 si existen registros persistentes.
2. Búsquedas fechadas en corpus y diccionarios, conservando las consultas y resultados.
3. Evaluación semántica con revisión humana y corpus de referencia.
4. Estudios de comprensión y consistencia interpretativa con participantes.
5. Comparación controlada para medir si una nueva denominación mejora la detección o comunicación de fenómenos frente a una condición sin nueva denominación.
