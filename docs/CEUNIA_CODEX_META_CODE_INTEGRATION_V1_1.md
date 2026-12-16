# Códice CEUNIA — Integración con MetaCode Ω 2.0

**Versión:** 1.1  
**Estado:** implementación propuesta en rama; conformidad pendiente de CI y revisión.

## Responsabilidades sin duplicación

- `ceunia/metacode/codex.py` representa unidades de código heterogéneas, relaciones, transformaciones, contexto y metadatos visuales.
- `ceunia/metacode/evolution.py` conserva la evaluación evolutiva de experimentos, Punto Albedrío y construcción de bundles CER.
- El Códice reutiliza `canonical_json` y `sha256_json` del registro evolutivo. No mantiene una segunda implementación de hash.
- `to_evolution_evidence` genera una nota tipada que puede conservarse en los metadatos/notas de un experimento. No sustituye `evaluate_experiment` ni decide por sí sola la evolución.

## Contrato de evidencia

| Clase | Tratamiento |
|---|---|
| Metáfora | Solo metafórico; no es evidencia empírica |
| Relato subjetivo | Se conserva como reporte subjetivo |
| Señal observada | Requiere medición definida |
| Medición instrumental | Registrada; requiere revisión del método |
| Experimento reproducible | Reportado; requiere auditoría |
| Replicación independiente | Declarada; requiere auditoría de artefactos y procedimiento |

Ninguna etiqueta ni hash convierte una afirmación en verdad validada. La integridad del contenido no prueba autoría, origen ni hora confiable.

## Reglas de identidad y transformación

1. Cada unidad mantiene identificador, tipo, fuente, contexto y hash.
2. Una traducción crea una unidad derivada y conserva el identificador/hash de origen.
3. La traducción hereda clase de evidencia y dominio; no puede elevarlos.
4. Tamaño, color, forma, posición y resaltado afectan la presentación, no la evidencia.
5. Las relaciones con referencias desconocidas fallan de forma cerrada; la genealogía `parent_code_ids` debe ser acíclica.
6. Toda unidad de tipo somático debe marcarse explícitamente como `restricted`; `public` e `internal` se rechazan.

## Flujo integrado

`Código → Códice → nota de evidencia → MetaCode Ω 2.0 → evaluación de experimento → Punto Albedrío → CER`

El Códice organiza la representación; MetaCode evalúa el reporte experimental. MCP puede transportar los objetos, pero no valida su contenido.

El puente recursivo MEIC/Punto Albedrío/CER está integrado en un módulo separado. La nota del Códice puede incorporarse a su contexto de evidencia, pero no hereda ni demuestra persistencia durable, autoría verificada o aprobación de ejecución.

## Verificación requerida

Ejecutar `python -m unittest discover -s tests -v` y `python -m py_compile ceunia/metacode/codex.py tests/test_metacode_codex_integration.py`. La integración no se considera terminada hasta que CI pase y se revise el diff contra `main`.
