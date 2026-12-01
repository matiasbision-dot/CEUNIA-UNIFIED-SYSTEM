# CEUNIA Ω14 — Identidad, Confianza y Consentimiento Federado

## Implementación propuesta
- Firmas Ed25519 sobre el contenido canónico del bundle.
- Verificación contra claves públicas previamente fijadas (key pinning).
- Rechazo de firmantes revocados y destinatarios incorrectos.
- Consentimiento explícito por instancia receptora y tipos de evento.
- Revocación de consentimientos para futuras exportaciones.
- Filtrado de eventos antes de firmar y registro de auditoría local.

## Dependencia
El módulo requiere el paquete Python `cryptography`. Las claves privadas se entregan al método de firma y no se almacenan en SQLite. Producción requiere un gestor de claves seguro, rotación, recuperación y revocación de claves, así como un proceso de distribución y verificación de claves públicas.

## Límites
Key pinning es una base de confianza manual, no una infraestructura de certificados. La revocación local no retira copias ya exportadas. Consentimiento controla futuras exportaciones desde esta instancia; no garantiza borrado remoto. Los permisos de la biblioteca no sustituyen autenticación de red ni controles del sistema operativo. Los hashes y firmas acreditan integridad/origen de la clave, no verdad del contenido ni legitimidad de quien controla la clave.

## Gobernanza
No compartir datos sensibles por defecto. Definir minimización, finalidad, vencimiento, revocación, retención, borrado remoto solicitado y auditoría. Cualquier importación debe permanecer separada y en cuarentena hasta validación. Ningún evento federado modifica automáticamente modelos, políticas o niveles de autonomía.

## Estado
Prototipo y pruebas unitarias propuestos en PR Draft. Requiere instalar `cryptography`; CI aún no confirmado. Sin despliegue, sincronización de red ni piloto con datos humanos.
