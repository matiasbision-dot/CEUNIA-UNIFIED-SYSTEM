# ETHERIA TRUST Ω v1.0
**Estado:** implementación local fail-closed fusionada en `main` mediante PR #300. Los adaptadores criptográficos y EAS son interfaces inyectables. No hay firma de producción, RPC, registro EAS ni transacción real.

## Objetivo
Separar identidad declarada, control criptográficamente autenticado y atestación externa verificada. Etheria no debe aceptar que un módulo cambie por sí mismo el estado a AUTHENTICATED o VERIFIED.

## Estados
- DECLARED: afirmación de identidad registrada, sin prueba externa.
- AUTHENTICATED: un adaptador criptográfico de confianza verificó una firma de desafío vinculada al subject, controlador y huella de clave.
- VERIFIED: un verificador independiente confirmó una attestation EAS, su schema, emisor, subject, red, transacción, bloque y ausencia de revocación.
- REVOKED: un verificador confirmó una revocación externa.
- UNKNOWN: identidad declarada cuyo estado no puede resolverse. No equivale a rechazo ni a autenticación.

## Contrato implementado
- `declare_identity`: genera identidad canónica y registro DECLARED con SHA-256.
- `authenticate_identity`: solo permite DECLARED → AUTHENTICATED mediante verificador de firma inyectado, challenge de al menos 32 caracteres, firma y coincidencia de huella.
- `verify_identity_attestation`: solo permite AUTHENTICATED → VERIFIED mediante verificador EAS, UID, subject coincidente, attester igual al controller, chain ID, transacción confirmada y no revocada.
- `revoke_identity`: permite pasar de VERIFIED a REVOKED solo con prueba externa de revocación confirmada y vinculada al controller.
- `set_unknown`: permite DECLARED → UNKNOWN sin promover evidencia.
- `verify_record_integrity`: detecta alteraciones del registro local.

Los callbacks son límites de confianza: en producción deben consultar un verificador independiente, validar firmas y datos EAS reales, y no aceptar respuestas del propio solicitante. Los tests usan dobles controlados y solo demuestran las reglas del contrato local.

## Esquema EAS
El archivo `schemas/etheria_identity_evidence_v1.json` define un schema candidato. Está en estado SCHEMA_DRAFT_NOT_REGISTERED. Antes de registrarlo se debe fijar red, UID del schema, política de emisores, contrato/resolver, revocación, custodia y revisión jurídica.

## Integración CEUNIA
CEUNIA/CER aporta el digest de evidencia; Etheria resuelve identidad y procedencia; Metaobservador revisa coherencia y contradicciones; Punto Albedrío recomienda continuar, revisar o abstenerse; un operador humano autorizado decide cualquier publicación externa; EAS aporta una declaración atribuible; Ethereum ofrece anclaje verificable de la transacción confirmada. Ninguna capa sustituye a las demás.

## Límites
- No maneja claves privadas ni implementa Ed25519/ECDSA.
- No llama RPC, no registra schemas, no emite attestations y no mintea NFT.
- Un hash no prueba autoría, originalidad, veracidad ni fecha histórica.
- AUTHENTICATED significa control de una clave bajo el método comprobado, no identidad civil.
- VERIFIED significa que una attestation específica fue verificada bajo una política y red determinadas, no que su contenido sea verdadero.
- Derechos de autor, licencias y derechos comerciales requieren acuerdos jurídicos externos.

## Pruebas
`python -m unittest discover -s tests -p 'test_etheria_trust.py' -v`
