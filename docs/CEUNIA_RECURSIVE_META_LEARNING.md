# CEUNIA Ω · Aprendizaje metapredictivo recursivo

## Estado
Implementación experimental, invocable por eventos. No es un servicio autónomo desplegado ni un predictor general.

## Ciclo
1. observe(stream_id, value, timestamp) recibe una observación numérica.
2. La predicción anterior se puntúa contra el valor observado.
3. Se calcula error absoluto y MAE móvil acotado.
4. Un predictor EWMA actualiza su estimación.
5. Hasta cuatro niveles meta ajustan el parámetro de adaptación y sus propias tasas según mejora o deterioro del error.
6. Cada evento incluye una instantánea del estado para recuperación determinista.
7. Si se inyecta Ω12, el evento se registra en la cadena hash compartida.
8. Al reiniciar, el motor verifica la integridad de Ω12 y reconstruye el último estado por flujo mediante replay ordenado.

## Límites y controles
- Es un predictor escalar de un paso; no infiere causalidad, intención, identidad ni estados mentales.
- La recursividad tiene límite configurable de 1 a 4 niveles.
- Parámetros acotados; valores no finitos y timestamps sin zona horaria se rechazan.
- Los eventos por flujo usan SHA-256 del identificador; no se persiste el ID original. SHA-256 sin secreto no garantiza anonimato frente a IDs predecibles.
- No existe ingestión, scheduler, ejecución continua ni integración de sensores en este módulo: el host debe invocar observe al recibir cada dato.
- La recuperación exige que el ledger exponga read_events y verify; si la cadena no valida, el motor falla cerrado.
- La persistencia Ω12 hereda sus límites documentados: SQLite local y cadena hash, no firma digital, almacenamiento distribuido, cifrado, ACL ni backup verificado.
- La calidad predictiva debe evaluarse por flujo y contra baselines antes de autorizar decisiones automáticas de impacto.

## Madurez
Código y pruebas automatizadas incorporados al PR. Validación CI del HEAD exacto pendiente. Despliegue e integración en tiempo real con fuentes externas: pendientes.
