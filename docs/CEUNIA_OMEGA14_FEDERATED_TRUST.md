# CEUNIA Ω14 — Identidad, Confianza y Consentimiento Federado

## Alcance implementado

Prototipo local de sobres de federación firmados, con consentimiento explícito por destinatario y tipo de evento.

- Firmas Ed25519 sobre el sobre canónico completo: protocolo, emisor, clave pública, destinatario, identificador único, fecha y bundle.
- Verificación contra claves públicas previamente fijadas (key pinning).
- Consentimiento explícito por instancia receptora y tipos de evento.
- Revocación y vencimiento de consentimientos para futuras exportaciones.
- Identificador único de sobre y registro persistente local para rechazar una repetición ya recibida.
- Registro de auditoría local de concesiones, revocaciones, firmas y verificaciones.

## Límites críticos

Esto es una capa de política y verificación local, no una red federada ni un vault de claves.

- Las claves privadas son suministradas por el llamador y nunca se almacenan en SQLite.
- Key pinning es una base de confianza manual, no una infraestructura de certificados.
- No existe distribución autenticada de claves, rotación, recuperación ni revocación global de claves.
- El identificador de sobre evita repetir el mismo sobre en esta base local; no proporciona consenso entre nodos ni protección frente a restauración de backups antiguos.
- La fecha firmada se valida como ISO-8601 con zona horaria, pero no se aplica una política universal de antigüedad o sincronización de relojes.
- La revocación local no retira copias ya exportadas. El consentimiento controla futuras exportaciones desde esta instancia; no garantiza borrado remoto.
- Los permisos de la biblioteca no sustituyen autenticación de red, autorización del sistema operativo ni protección del dispositivo.
- Las firmas acreditan integridad y control de una clave fijada, no la verdad del contenido ni la legitimidad de quien controla esa clave.
- No hay transporte de red, cifrado en tránsito, cifrado en reposo, sincronización automática ni importación directa a Memoria Viva.

## Puertas antes de cualquier piloto real

1. Gestor de claves seguro, distribución autenticada, rotación, recuperación y revocación.
2. Política de replay y recuperación que contemple backups, restauraciones y concurrencia.
3. Autenticación mutua de instancias y transporte seguro.
4. Clasificación/minimización de datos, consentimiento verificable y retención/borrado.
5. Pruebas independientes de seguridad, análisis de amenazas y revisión de implementación.
6. Integración tipada con Ω13 solo después de validar el contrato y mantener los eventos remotos en cuarentena.

## Estado

Prototipo local con pruebas unitarias. No implica despliegue, sincronización de instancias reales, uso de datos humanos ni seguridad productiva.