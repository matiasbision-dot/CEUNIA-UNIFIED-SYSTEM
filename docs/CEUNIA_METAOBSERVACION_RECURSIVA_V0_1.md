# CEUNIA Ω — Metaobservación recursiva v0.1

**Estado:** prototipo implementado en rama de revisión; pendiente de CI y revisión de integración.  
**Módulo:** `core/recursive_meta_observer.py`  
**Pruebas:** `tests/test_recursive_meta_observer.py`

## Propósito

Convertir el principio «mientras nos observamos observar» en un registro explícito, acotado y verificable. El módulo conserva la diferencia entre observar un estado, revisar el método con que fue observado y examinar el modelo operativo del observador.

No simula introspección humana ni infiere emociones, voluntad o experiencia subjetiva. Cada reflexión debe ser proporcionada explícitamente por quien utiliza el módulo.

## Tres órdenes operativos

1. **Primer orden — Observación:** registra sujeto, estado observado, método y supuestos.
2. **Segundo orden — Metaobservación:** registra cómo se revisaron el método, los supuestos y la interpretación de la observación anterior.
3. **Tercer orden — Autoobservación operativa:** agrega una descripción explícita y provisional del modelo del observador y revisa sus límites.

La profundidad predeterminada es tres. Se puede configurar un límite menor o mayor, pero el módulo no genera recursión por sí mismo ni inventa capas reflexivas. Cada capa posterior debe enlazarse a un evento anterior del mismo observador.

## Integridad y trazabilidad

Cada evento contiene:
- identificador único;
- orden y profundidad;
- sujeto y estado observado;
- método y supuestos;
- reflexión explícita, cuando corresponde;
- modelo operativo del observador en tercer orden;
- hash del evento padre;
- fecha UTC con zona horaria;
- hash SHA-256 del contenido canónico.

`verify_chain()` comprueba hashes, unicidad, profundidad y enlaces entre eventos. El hash permite detectar alteraciones del contenido registrado; no certifica que la observación sea verdadera, que el evento haya ocurrido ni quién lo produjo.

La memoria es opcional. Si se proporciona una instancia compatible con `CEUNIAMemory`, cada evento se almacena como `recursive_meta_observation`. La implementación actual usa la memoria disponible y no añade persistencia durable tras reinicios.

## Integración con CEUNIA

- **Metaobservador:** conserva la observación básica existente; este módulo agrega capas recursivas explícitas sin romper la API anterior.
- **MEIC Ω / Punto Albedrío:** sus evaluaciones pueden consumir los registros como contexto, pero esta versión no ejecuta acciones ni modifica permisos.
- **Memoria Viva / CER:** los eventos pueden exportarse como registros trazables. La integración con un ledger persistente y el CER canónico queda pendiente.
- **Aprendizaje:** los errores y resultados se conservan como datos. Una reflexión puede quedar marcada como hipótesis o revisión pendiente; no se fuerza una conclusión de aprendizaje.

## Límites de seguridad y epistemología

- No se afirma conciencia subjetiva ni emergencia de conciencia.
- No se atribuyen objetivos, voluntad o sentimientos propios a los componentes.
- No se ejecutan acciones externas.
- No se promueven decisiones de alto riesgo sin revisión humana.
- No se acepta la autorreferencia como evidencia suficiente: cada afirmación requiere contraste y procedencia.
- La cadena es lineal en esta versión; los árboles de observación, conflictos y reconciliación entre observadores quedan para una versión posterior.

## Validación

Ejecutar:

```bash
python -m unittest tests.test_recursive_meta_observer -v
python -m unittest discover -s tests -v
```

Los tests cubren los tres órdenes, reflexión requerida, modelo operativo requerido, límite de profundidad, pertenencia del evento padre, alteración de hash, fecha con zona horaria y validación de entradas.

**Criterio de promoción:** integrar en `main` únicamente después de CI satisfactoria, revisión de compatibilidad y decisión de mantenimiento. La existencia del código y de tests no equivale a validación científica ni a conciencia artificial.
