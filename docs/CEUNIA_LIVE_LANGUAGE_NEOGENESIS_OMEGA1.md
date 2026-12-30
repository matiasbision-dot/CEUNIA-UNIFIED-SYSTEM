# CEUNIA · Integración viva de lenguaje y Neogénesis Ω³

**Versión:** 1.0.0  
**Estado:** ejemplo ejecutable local y prueba de integración; pendiente de CI sobre esta rama.

## Propósito

Este ejemplo recorre en una sola ejecución dos entradas lingüísticas distintas:
1. Un candidato de vocabulario creado por NEOLEX Ω.
2. Un score multimodal de Música de Tercer Orden Ω.

Ambas se registran como hipótesis en el mismo `NeogenesisRuntime`. Después, el Metaobservador Ω³ examina la cadena sin modificarla.

## Ejecutar

```bash
python -m examples.neogenesis_live_language_demo
python -m unittest discover -s tests -p 'test_neogenesis_live_language_demo.py' -v
```

## Resultado esperado

- Dos eventos `hypothesis` en una única cadena.
- Evidencia `unknown` conservada para ambos.
- Una observación Ω³ con dos eventos y dos elementos desconocidos.
- Sin adopción de vocablos ni de convenciones musicales.
- Sin autorización ni ejecución externa.

## Límites

El ejemplo utiliza un runtime en memoria y datos declarativos. No representa persistencia durable, procesamiento de audio, reproducción musical, control de iluminación, conexión a hardware ni prueba de universalidad. Para persistencia, el runtime debe construirse con el event sink/ledger compartido existente y sus controles de acceso.
