# CEUNIA Ω3.3+ | Gobernanza de evolución metaobservada

Esta capa reúne cinco capacidades complementarias alrededor del benchmark instrumentado. Son primitivas consultivas y trazables, no autonomía irrestricta.

## 1. Metaauditoría
Comprueba inventario de artefactos, referencias de evidencia, SHA-256 declarado y estado/conclusión de CI. Ausencias producen ABSTAIN; fallas producen FAIL. La presencia de un hash no prueba por sí sola la validez del contenido.

## 2. Memoria Viva
Ledger append-only con secuencia, atribución, timestamp, referencias de evidencia y encadenamiento SHA-256. La verificación detecta alteraciones; la persistencia y replicación son responsabilidad del adaptador de almacenamiento. No sustituye firmas digitales ni sellado temporal externo.

## 3. Punto Albedrío
Una recomendación explícita de metaobservación cuando existen alternativas y evidencia. El resultado no otorga autorización ni ejecuta acciones. Si faltan referencias de evidencia, espera.

## 4. Serendipia y Serendipia Institucional
Los hallazgos inesperados nacen como PENDING_VALIDATION o UNVERIFIED. Solo pasan a VALIDATED con evidencia de validación. El valor institucional se registra únicamente cuando la validación resulta SUPPORTED. No se presume adopción real.

## 5. INTER-IA
Compara propuestas por evidencia, atribución, replicaciones independientes y calidad declarada. Recomienda revisión, nunca ejecuta ni adjudica autoría sin registro.

## Flujo integrado
Observar → Registrar en Memoria Viva → Metaauditar → Simular/contrastar propuestas INTER-IA → Punto Albedrío → Validar descubrimientos → Medir Potercia/Metapotercia → Aprender → actualizar estado.

## Contratos y límites
- Toda decisión relevante conserva evidencia y atribución.
- Los estados ausentes no se convierten en ceros ni éxitos.
- El PA es deliberativo y consultivo.
- Las métricas sintéticas no equivalen a eficacia real.
- Ninguna salida acredita conciencia subjetiva.
- La capa no concede permisos, no ejecuta acciones externas y no reemplaza revisión humana.

## Validación
Pruebas unitarias cubren abstención por evidencia ausente, detección de manipulación del ledger, límites de PA, validación de serendipia y contratos de propuestas INTER-IA.
