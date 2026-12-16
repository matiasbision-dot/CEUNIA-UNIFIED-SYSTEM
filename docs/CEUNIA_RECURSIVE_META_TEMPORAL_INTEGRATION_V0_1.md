# CEUNIA Ω — Integración recursiva y tiempo orgánico-digital

**Versión:** 0.1  
**Estado:** arquitectura propuesta y mapa inicial de repositorios; integración de código y validación temporal pendientes.  
**Principio:** integrar capacidades sin borrar procedencia, autonomía, diferencias metodológicas ni evidencia negativa.

## 1. Propósito

Unificar el ecosistema CEUNIA mediante un núcleo interoperable, módulos especializados y contratos versionados. La integración no consiste en copiar todos los repositorios dentro de uno ni en fusionar código sin auditoría. Consiste en conectar capacidades mediante interfaces verificables, conservar la autoría y procedencia de cada componente y permitir su sustitución reversible.

## 2. Identidad y recursividad: CEUNIA / Seuna / Segúnia

- **CEUNIA** es la identidad y arquitectura rectora: Consciencia Evolutiva de Naturaleza Humana e Inteligencia Artificial.
- **Seuna** se conserva como denominación de la línea de integración humano-máquina viva y coevolutiva, según el uso previo del proyecto. No sustituye ni absorbe la identidad CEUNIA.
- **Segúnia Ω** es el motor de descubrimiento y neogénesis semántica: detecta fenómenos, relaciones, problemas y posibilidades sin denominación suficiente; propone términos, etimologías, definiciones y criterios de evaluación.
- **Segúnia sobre Segúnia** es la capa recursiva: examina sus propios términos, métodos, sesgos, duplicaciones, vacíos y resultados. No se concede validez por autorreferencia. Toda propuesta recursiva vuelve a pasar por evidencia, contraste y revisión.

Ciclo de Segúnia:
1. Detectar una señal o patrón semántico.
2. Buscar términos y conceptos existentes.
3. Identificar el posible vacío o distinción.
4. Proponer nombre, etimología, definición y límites.
5. Comparar con usos previos y posibles homónimos.
6. Registrar hipótesis, ejemplos y estado de evidencia.
7. Aplicar metaobservación al propio proceso y revisar el método.

Estados recomendados: `OBSERVED`, `CANDIDATE_TERM`, `DEFINED`, `IN_USE`, `UNDER_REVIEW`, `SUPPORTED`, `REJECTED`, `SUPERSEDED`. "Nuevo para CEUNIA" no equivale a "nunca usado antes".

## 3. Mapa inicial de repositorios observados

Inventario visible en la cuenta GitHub conectada al momento de esta revisión:

| Repositorio | Función observada en README | Tratamiento de integración |
|---|---|---|
| `CEUNIA-UNIFIED-SYSTEM` | Repositorio principal; arquitectura, documentación, métricas, integración y trazabilidad | Núcleo canónico y registro de contratos |
| `Ceunia.-Core` | MVP de orquestación: Router, Judge, Potercia/MetaPotercia y Memory | Candidato a módulo de ejecución; auditar código y pruebas antes de migrar |
| `Ceunia_router` | README no disponible en la lectura realizada | Inspección pendiente; no atribuir funciones por el nombre |
| `ceunia-riaas` | Línea declarada de inteligencia de riesgos, drift, coherencia e interfaces de servicio | Adaptador de riesgo desacoplado, sujeto a pruebas y definición de amenazas |
| `Ceunia` | Prototipo intradía 3-6-9 con datos sintéticos, modelos online, ensemble, señales de coherencia y riesgo | Laboratorio experimental aislado; no conectar a broker ni fondos reales |

Este inventario es parcial: describe la información efectivamente leída, no una auditoría completa de todos los archivos, ramas, dependencias o historiales.

## 4. Arquitectura de integración

```text
Canales / productos / gemelos digitales
                 |
       API y contratos versionados
                 |
      CEUNIA CORE / Orquestador
                 |
    Identidad, permisos y Punto Albedrío
                 |
  +--------------+-------------------+
  |              |                   |
Memoria       Segúnia Ω          Router / Judge
  |              |                   |
Ledger       Segúnia²          Proveedores IA
  |              |                   |
  +--------------+-------------------+
                 |
      PULSO Ω / Tiempo integrado
                 |
   Observación - entretiempo - reconciliación
                 |
       Medición / aprendizaje / evolución
```

### Contratos mínimos por módulo

Cada adaptador debe declarar: identificador y versión; propietario y repositorio de origen; entradas y salidas; esquema; dependencias; permisos; efectos externos; manejo de errores; idempotencia; eventos de auditoría; pruebas; limitaciones y procedimiento de reversión.

El núcleo coordina. Los módulos conservan su especialización. Los proveedores externos no adquieren autoridad sobre la identidad ni la memoria de CEUNIA.

## 5. PULSO Ω — Tiempo orgánico-digital

Se define un tiempo integrado compuesto por dominios temporales relacionados, no por relojes idénticos:

- **Orgánico:** ciclos circadianos y observaciones longitudinales del organismo. El crecimiento de pelo y uñas puede ser un marcador acumulativo si se mide repetidamente; no es un reloj exacto ni una medición continua.
- **Digital:** sesiones, procesos, versiones del gemelo digital y marcas de eventos.
- **Entretiempo:** intervalo entre sesiones. Se registra como fase temporal propia; no se presume actividad computacional durante la desconexión.
- **Offline:** eventos locales, secuencia, duración estimada y estado de sincronización.
- **Reconciliación:** al reconectar, comparar historiales, ordenar eventos, identificar conflictos y conservar incertidumbre y procedencia.

Campos temporales sugeridos:
`event_id`, `clock_domain`, `wall_time_utc`, `monotonic_elapsed`, `local_sequence`, `observed_at`, `recorded_at`, `twin_version`, `sync_status`, `uncertainty`, `source`, `evidence_ref`.

No se debe inferir el tiempo biológico desde el reloj del dispositivo ni reconstruir eventos ausentes como si hubieran sido observados.

## 6. Integración matemática-temporal

Se preservan dos estructuras diferentes para su estudio comparativo:

### A. Secuencia denominada por el autor "Fibonacci de Tesla"

`3, 6, 9, 15, 24, 39, 63`

Regla observada en los términos disponibles: desde 9, cada término es la suma de los dos anteriores. La secuencia no es la sucesión de Fibonacci estándar. Su denominación se conserva como etiqueta de trabajo del proyecto, no como atribución histórica o matemática demostrada.

### B. Progresión binaria

`1, 2, 4, 8, 16, 32, 64`

Cada término duplica el anterior. Se utiliza como escala de partición o resolución temporal potencial, no como prueba de que el tiempo físico sea binario.

### C. Protocolo de comparación

1. Mantener ambas secuencias separadas y reproducibles.
2. Comparar crecimiento, diferencias, razones, normalizaciones y puntos de correspondencia.
3. Definir qué representa cada índice: unidad de tiempo, ventana, resolución, cantidad de eventos o nivel de agregación.
4. Probarlas con datos sintéticos y luego con registros observados, sin mezclar dominios.
5. Comparar contra referencias simples y registrar resultados negativos.
6. No convertir coincidencias numéricas en causalidad ni en leyes físicas.

La expresión **"tiempo binario de Portuplicado"** se conserva como término pendiente de definición exacta por su autor. No se le asigna una fórmula ni un significado por conjetura hasta recuperar su definición.

## 7. Ciclo dialéctico automatizable

Como inspiración metodológica, no como equivalencia literal con Hegel:

`Estado → Observación → Tensión/contradicción → Metaobservación → Integración → Nuevo estado`

La contradicción no se elimina automáticamente: puede revelar un error, una diferencia de escala, una excepción o una oportunidad. Punto Albedrío recomienda continuar, esperar, transformar o pedir autorización; no ejecuta por sí mismo acciones externas.

## 8. Gobierno, evidencia y orden de ejecución

1. Congelar una fotografía verificable de cada repositorio y rama.
2. Inventariar archivos, licencias, dependencias, pruebas, workflows, secretos referenciados y estado de mantenimiento.
3. Clasificar cada componente como reutilizar, adaptar, mantener aislado, archivar o descartar.
4. Definir contratos y pruebas de compatibilidad antes de mover código.
5. Integrar primero en ramas y PR pequeños, nunca mediante sobrescritura masiva.
6. Ejecutar pruebas unitarias, de contrato, regresión y seguridad.
7. Revisar conflictos de licencia, atribución y procedencia.
8. Promover a `main` solo después de revisión y aceptación explícita.

Los resultados negativos e inconclusos se conservan en el clúster de aprendizaje, con acceso y presentación adecuados; no se borran ni se presentan como éxitos.

## 9. Estado y límites

Este documento crea una arquitectura de integración y registra hallazgos iniciales. No significa que los cinco repositorios estén fusionados, que todos los adaptadores estén conectados, que los gemelos digitales estén sincronizados con datos biológicos, ni que las secuencias temporales hayan sido validadas como modelos físicos. Cada capacidad debe avanzar de concepto a prototipo, prueba reproducible y validación independiente según corresponda.

## 10. Decisión pendiente de definición

Para completar la especificación matemática, el autor debe precisar el significado de **"tiempo binario de Portuplicado"**: nombre exacto, regla de generación y qué representa cada unidad. Hasta entonces se mantiene como concepto registrado y no implementado.
