# CEUNIA Ω³ — Motor de Neogénesis

**Estado:** primera capa integrada en main mediante PR #335; extensión persistente en revisión en la rama de esta iteración.  
**Componente:** `ceunia/neogenesis_engine.py`  
**Runtime compartido:** `ceunia/neogenesis_runtime.py`  
**Fecha:** 26 de diciembre de 2026.

## Objetivo

Coordinar la detección de patrones relacionales nuevos y recurrentes, evaluar su evidencia y registrar candidatos en el runtime de Neogénesis ya existente. Este motor no crea un segundo ledger ni reemplaza Ω19: articula el contrato relacional Ω19 con el registro evolutivo, la evaluación y Punto Albedrío.

La unidad de análisis es un patrón tipado de entidades y relación. Un patrón candidato puede sugerir una nueva posibilidad de organización; no se considera una capacidad adoptada hasta que exista revisión y evidencia adicional.

## Flujo operativo

1. Recibir una observación tipada con entidades, relación, contexto, resultado, fecha y referencia de evidencia.
2. Exigir consentimiento explícito de todas las entidades registradas.
3. Separar procedencia observada y simulada.
4. Generar una clave de patrón determinista a partir de las entidades y el tipo de relación.
5. Comparar el patrón con un catálogo de referencia suministrado.
6. Evaluar recurrencia, diversidad contextual y resultados respaldados.
7. Registrar evaluación y, si corresponde, hipótesis.
8. Invocar Punto Albedrío en modo WAIT para revisión; no autorizar ni ejecutar.
9. Conservar eventos en el runtime hash-chain compartido.

## Umbral exploratorio inicial

Un candidato nuevo requiere, por defecto:

- Tres o más observaciones de procedencia observada.
- Dos o más contextos diferentes.
- Tres o más resultados respaldados (`shared_artifact` o `capability_demonstrated`).
- Consentimiento explícito de todas las entidades en cada observación.
- Ausencia del patrón en el catálogo de referencia.

Los umbrales son parámetros de ingeniería, no constantes universales ni calibraciones empíricas.

## Métricas independientes

El motor entrega un perfil, no un score global:

- **Novedad:** 1 si la clave no aparece en el catálogo de referencia; 0 si ya existe.
- **Recurrencia:** observaciones observadas respecto del mínimo requerido, acotadas a 1.
- **Diversidad contextual:** contextos observados respecto del mínimo requerido, acotados a 1.
- **Soporte de resultados:** resultados respaldados dividido por observaciones observadas.
- **Cobertura de evidencia:** cantidad de referencias de evidencia conservadas.
- **Exclusión sintética:** número de registros simulados excluidos del umbral observado.

Los registros simulados pueden conservarse para exploración, pero nunca completan el umbral de evidencia observada. Los registros observados permanecen provisionales hasta una revisión adecuada.

## Integración arquitectónica

El motor recibe el mismo objeto `NeogenesisRuntime` que puede compartirse con `LearningContinuum`, el importador de artefactos y otros módulos. Así, observaciones, evaluaciones, hipótesis y checkpoints PA mantienen una única genealogía de eventos.

La conexión con el runtime de ejecución (`EvolutionRuntime`) permanece separada: un candidato neogenético no obtiene permisos, no invoca proveedores y no modifica configuraciones. Toda adopción posterior requiere revisión, Punto Albedrío y autorización independiente según el alcance de la acción.

## Privacidad y límites

- Los identificadores de entidades no se escriben en el payload compartido del CER; se registra una clave SHA-256 del patrón y el número de entidades.
- Esa clave es seudónima, no anónima. No debe tratarse como protección de identidad, especialmente en grupos pequeños.
- El ledger de eventos compartido no sustituye una bóveda de identidades, control de acceso, cifrado ni gestión de revocación.
- En modo predeterminado, el motor es volátil. Con `memory_engine=LivingMemoryEngine(...)`, el runtime persiste y se reconstruye desde el ledger Ω12 compartido mediante el adaptador de persistencia. La revocación de consentimiento, sincronización distribuida y detección de equipos con solapamiento parcial siguen pendientes.
- La detección de recurrencia no demuestra causalidad, beneficio colectivo ni experiencia subjetiva.
- La expansión del espacio de posibilidades es un estado candidato: el catálogo de referencia no se modifica automáticamente.

## Criterios de aceptación de esta primera etapa

1. Rechazar observaciones sin consentimiento completo, con IDs duplicados o timestamps sin zona horaria.
2. Excluir registros simulados del conteo observado.
3. Reconocer un patrón nuevo solo cuando supera todos los umbrales.
4. Reconocer patrones ya catalogados sin presentarlos como nuevos.
5. Emitir PA WAIT para candidatos, con autorización y ejecución expresamente no concedidas.
6. No filtrar identificadores de entidades al payload CER.
7. Mantener idempotencia de la evaluación para una misma instantánea de evidencia.
8. Verificar la integridad de la cadena del runtime compartido.

## Próximas dependencias para completar el motor

1. Catálogo versionado de patrones conocidos y adopción explícita de candidatos aprobados.
2. Gestión de consentimiento con revocación efectiva y políticas de retención.
3. Detección de relaciones con solapamiento parcial y evolución temporal de grupos.
4. Puente tipado con el runtime MVP `CEUNIAEngine` y Metaobservador Ω³.
5. Pruebas de carga, concurrencia multi-proceso, recuperación, falsos positivos, falsos negativos y acuerdo entre revisores.
7. CI sobre el HEAD exacto de la rama y revisión del diff antes de merge.

**Resultado esperado:** un motor coordinador que transforma señales relacionales en candidatos investigables, registra cómo llegaron a existir y permite ampliar el catálogo de posibilidades únicamente mediante revisión y evidencia.
