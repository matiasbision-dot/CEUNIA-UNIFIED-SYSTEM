# CEUNIA Ω13 — Memoria Evolutiva Federada

## Alcance implementado
Prototipo de intercambio portable entre instancias mediante bundles JSON versionados. Cada origen conserva su propia secuencia de eventos y cadena SHA-256. La instancia receptora valida el bundle completo antes de importarlo.

## Comportamiento
- Exportación de eventos y metadatos verificables.
- Verificación de protocolo, secuencia, payload hash, hash de evento y continuidad de cadena.
- Importación idempotente: los mismos eventos se reconocen como duplicados.
- Conflictos de identidad/secuencia rechazan la importación.
- Los eventos remotos permanecen separados por source_id; no se mezclan con la memoria local.
- Registro básico de auditoría de importaciones.
- Política de capacidades por rol (viewer/exporter/importer/operator).

## Límites críticos
Los roles son controles de política dentro de la biblioteca, no autenticación de usuarios ni autorización segura de red. source_id es una etiqueta declarada por el emisor, no una identidad criptográficamente acreditada. No hay cifrado en tránsito/reposo, firma digital, gestión de claves, consenso, resolución automática de conflictos, sincronización en tiempo real ni anclaje externo. Un emisor puede crear una cadena válida con datos falsos. Hashes prueban consistencia interna, no veracidad.

## Gobernanza recomendada antes de producción
1. Identidad por instancia y claves protegidas, con firmas verificables y rotación/revocación.
2. Consentimiento explícito y alcance de datos compartidos por origen/destino.
3. Minimización de datos y clasificación; excluir secretos y datos sensibles por defecto.
4. Política de retención, borrado y exportación revisada legalmente.
5. Conflictos siempre en cuarentena para revisión humana; no fusionar automáticamente decisiones ni cambiar políticas.
6. Cifrado, control de acceso real, transporte autenticado, backups y auditoría independiente.

## Estado
Código y pruebas unitarias propuestos en PR Draft. No implica despliegue, CI aprobado, conexión de instancias reales, datos humanos, aprendizaje automático, cambio de permisos o autonomía.


## Estado y límites actualizados
El importador/exportador valida forma, secuencia, timestamps, payloads, hashes, IDs únicos e idempotencia; las entradas remotas permanecen separadas por `source_id`. El identificador de origen sigue siendo una etiqueta declarada, no identidad autenticada. Esta capa no firma bundles ni cifra datos; el contrato Ed25519 Ω14 es una capa separada y no debe considerarse disponible hasta superar su propia revisión de seguridad. Un bundle íntegro puede contener datos falsos.
