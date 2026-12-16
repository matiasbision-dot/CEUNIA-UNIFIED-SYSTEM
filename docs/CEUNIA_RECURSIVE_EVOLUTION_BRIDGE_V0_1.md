# CEUNIA Recursive Evolution Bridge v0.1

**Estado:** implementación propuesta en rama dependiente del PR #162; requiere CI y revisión antes de fusionar.

## Flujo integrado

1. Registra observación de primer orden.
2. Registra metaobservación de segundo orden, enlazada al primer evento.
3. Registra revisión de tercer orden con modelo operativo explícito.
4. Envía el contexto a `MEICStaff`, que evalúa alternativas mediante Punto Albedrío.
5. Genera un registro CER que enlaza IDs y hashes de las observaciones, el hash del contexto MEIC y la decisión.
6. Persiste el CER en la memoria configurada.

## Límites de autoridad

- El puente devuelve evaluación y recomendación; no ejecuta alternativas.
- Acciones externas, irreversibles, de riesgo o incertidumbre elevados continúan bajo revisión humana según las reglas de MEIC Ω.
- `human_authorized` es un dato explícito de entrada y no concede permisos técnicos ni activa ejecución.
- El registro de hashes aporta integridad del contenido, no prueba verdad, autoría ni sello temporal externo.
- La memoria usada es la implementación existente de CEUNIAMemory, en proceso. La secuencia de eventos no es una transacción distribuida y puede conservar observaciones parciales si una etapa posterior falla. No se afirma recuperación tras reinicio.

## Validación

```bash
python -m unittest tests.test_recursive_evolution_bridge -v
python -m unittest discover -s tests -v
```

Los tests verifican el enlace de tres órdenes con la decisión MEIC/CER y el enrutamiento a revisión humana de una alternativa externa e irreversible.
