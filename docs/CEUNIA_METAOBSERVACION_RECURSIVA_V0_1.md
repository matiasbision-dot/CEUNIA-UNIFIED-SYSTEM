# CEUNIA Ω — Metaobservación recursiva v0.2

**Estado:** propuesta de endurecimiento en rama de revisión; pendiente de CI y revisión humana.  
**Módulo:** `core/recursive_meta_observer.py`  
**Pruebas:** `tests/test_recursive_meta_observer.py`

## Cambio principal: bosque de observaciones

La v0.1 verificaba una única secuencia lineal y trataba cada evento como si el anterior fuera necesariamente su padre. Eso rechazaba observaciones independientes y ramas alternativas legítimas.

La v0.2 modela el historial como un **bosque dirigido de cadenas**:
- cada observación raíz inicia una cadena independiente (profundidad 1);
- una observación posterior puede enlazarse explícitamente a cualquier evento anterior de la misma instancia;
- varios eventos pueden revisar el mismo padre y formar ramas hermanas;
- un padre debe existir antes que su hijo, pertenecer al historial local y conservar un hash válido.

## Integridad y persistencia

`verify_chain()` comprueba:
- integridad SHA-256 del contenido canónico;
- identificadores y hashes de evento no duplicados;
- raíces con profundidad y orden correctos;
- existencia del padre, enlace y profundidad coherentes;
- orden temporal de inserción del grafo (el padre debe preceder al hijo).

La escritura en memoria ocurre antes de incorporar el evento al historial en memoria. Si el método `store` falla o devuelve `False`, el evento no se confirma en `history()`. Esto evita un estado parcial dentro del observador cuando el adaptador rechaza la escritura. No ofrece transacciones distribuidas ni persistencia durable por sí mismo.

## Límites

- Un hash detecta alteraciones del contenido, pero no prueba verdad, autoría ni fecha externa.
- La memoria base de CEUNIA sigue siendo almacenamiento en proceso; no se afirma recuperación tras reinicio.
- No se infieren sentimientos, voluntad ni experiencia subjetiva.
- No se ejecutan acciones externas ni se modifican permisos.
- La recursión sigue siendo explícita y acotada por `max_depth`.

## Validación

Ejecutar:

```bash
python -m unittest tests.test_recursive_meta_observer -v
python -m unittest discover -s tests -v
```

La suite ampliada cubre cadenas independientes, ramas hermanas, enlaces de padre alterados y rechazo de escritura de memoria, además de los controles existentes.

**Criterio de promoción:** integrar en `main` solo después de CI satisfactoria y revisión. Esta implementación es una mejora funcional verificable, no una validación científica de conciencia artificial.
