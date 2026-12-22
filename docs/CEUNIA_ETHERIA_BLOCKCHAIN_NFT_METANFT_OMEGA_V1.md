# CEUNIA · ETHERIA · Blockchain · NFT · MetaNFT Ω v1

**Estado:** integración de código y documentación incorporada a `main` mediante PR #298; manifiestos MetaNFT y anclajes Ethereum operan en modo local/offline. No hay minteo, firma, RPC, wallet, transacción ni despliegue de contrato.

## 1. Propósito

Integrar identidad y procedencia Etheria con el registro evolutivo CEUNIA, artefactos CER, memoria verificable Ω12, memoria federada Ω13, Metaobservador, Punto Albedrío, INTER-IA y la futura representación NFT/MetaNFT.

**Módulos CEUNIA producen evidencia → CER la estructura → Etheria relaciona identidad, procedencia y atribución → MetaNFT empaqueta versiones, relaciones y referencias → Ethereum/EAS puede anclar o atestar hashes → verificadores comprueban integridad y estado.**

## 2. Responsabilidades sin duplicación

| Capa/módulo | Responsabilidad |
|---|---|
| CEUNIA Core / Singular | Produce artefactos, decisiones, capacidades y versiones. |
| INTER-IA | Identifica módulo/agente productor y normaliza referencias; no acredita identidad externa. |
| Metaobservador / MetaXoMeta | Revisa coherencia, procedencia, evidencia, cambios y contradicciones. |
| Punto Albedrío | Gate consultivo antes de publicar, certificar, firmar, mintear, transferir o ejecutar acciones externas. |
| Living Memory Ω1 / Ω12 | Conserva episodios y eventos; Ω12 aporta persistencia SQLite y hash chain local. |
| Ω13 Memoria Federada | Intercambia bundles versionados e idempotentes; source_id sigue siendo declarado hasta autenticación criptográfica. |
| CER / MetaCode | Produce expediente estructurado, referencias de evidencia y SHA-256. |
| Etheria | Identidad digital, procedencia, relaciones de contribución, versiones y atestaciones. No es wallet ni token. |
| Ethereum Anchor | Prepara anclaje offline del digest CER/MetaNFT; no transmite ni verifica por RPC. |
| EAS | Capa propuesta para attestations tipadas y revocables; UID, schema y emisor deben verificarse. |
| NFT | Representación tokenizada de activo/version bajo ERC-721 o ERC-1155. No confiere derechos automáticamente. |
| MetaNFT | Registro relacional/versionado que vincula activos, evidencias, contribuyentes declarados, procedencia, attestations, derechos declarados y linaje. No implica minteo. |

## 3. Contrato MetaNFT

El módulo ceunia/blockchain/meta_nft.py crea un manifiesto determinista y dispone de adaptadores directos desde CER, Ω12 y Ω13. Cada adaptador conserva la procedencia y el estado epistemológico; Ω12 vuelve a calcular la cadena exportada y Ω13 valida el bundle completo con el verificador nativo antes de aceptarlo. Ninguno convierte source_id o una cadena hash en identidad autenticada. El estado de evidencia predeterminado para memorias importadas es UNKNOWN.
- Identidad del activo, tipo y versión.
- Referencias a CER/módulos con SHA-256 y estado epistemológico: OBSERVED, REPORTED, SIMULATED, REPRODUCED, INDEPENDENTLY_REVIEWED, UNKNOWN o NEGATIVE.
- Contribuyentes declarados y base de atribución.
- Relaciones y linaje entre versiones/activos.
- Referencias opcionales a attestations EAS.
- Declaración de derechos, licencia, uso comercial y política de transferencia.
- Estándar objetivo ERC-721 o ERC-1155, red y chain ID.
- Huella meta_nft_sha256 para detectar cambios locales.

El estado permanece PREPARED_NOT_MINTED. prepare_meta_nft_ethereum_anchor reutiliza ceunia/blockchain/ethereum_anchor.py para preparar un manifiesto PREPARED_NOT_BROADCAST.

## 4. Modelo MetaNFT

No es solo una imagen o archivo. Es una unidad de procedencia evolutiva:
- Identidad: asset_id persistente y versión.
- Origen: módulo, agente/instancia, repositorio, commit y CER relacionado.
- Evidencia: referencias hashadas con nivel epistemológico explícito.
- Linaje: parent_asset_id, versiones sucesoras y relaciones.
- Atribución: contribuyentes declarados, rol y fundamento; identidad verificada queda fuera de este prototipo.
- Atestación: UID EAS, schema y emisor, cuando existan y se verifiquen.
- Representación: ERC-721 para activos/versiones individualizables; ERC-1155 para clases/series de unidades equivalentes, sujeto a decisión de diseño.
- Derechos: licencia y condiciones explícitas fuera de la mera propiedad del token.

Familias futuras: CEUNIA Core, protocolos PA, experimentos reproducibles, whitepapers, módulos, versiones de software, identidades de Singular con consentimiento y certificados de contribución. No tokenizar conversaciones privadas, datos personales ni recuerdos sensibles.

## 5. Flujo transversal

1. Un módulo emite evento/artefacto con ID, versión, origen y estado de evidencia.
2. CER/MetaCode genera bundle y digest.
3. Ω12 registra el evento en cadena local verificable.
4. Ω13 exporta/importa bundle manteniendo aislamiento por origen.
5. Etheria resuelve referencias de identidad/procedencia; no convierte etiquetas declaradas en identidades verificadas.
6. Metaobservador revisa coherencia, duplicados, contradicciones y estado de evidencia.
7. PA recomienda PROCEED, HOLD, REVISE, REQUEST_HUMAN_REVIEW o ABSTAIN. No firma ni autoriza.
8. MetaNFT empaqueta manifiesto de activo y calcula huella.
9. Operador autorizado decide si prepara attestation EAS o anclaje Ethereum.
10. Proceso de firma/minteo separado, con custodia de claves, presupuesto, contrato auditado y autorización explícita, transmite la operación.
11. Verificador independiente confirma chain ID, contrato, evento, digest, bloque, finalización y revocación.
12. CER conserva referencias al comprobante externo; contenido completo permanece fuera de cadena.

## 6. Estados de madurez

CONCEPT → LOCAL_MANIFEST_PREPARED → PA_REVIEWED → HUMAN_AUTHORIZED → SIGNED → BROADCAST → CONFIRMED → INDEPENDENTLY_VERIFIED.

Estados adicionales: REJECTED, REVOKED, SUPERSEDED, EXPIRED, UNKNOWN.

El código entregado cubre preparación local, verificación del manifiesto, adaptación desde CER, verificación de cadenas Ω12/Ω13 y preparación del anclaje tipado. No implementa firma, broadcast, confirmación o verificación independiente.

## 7. EAS, Ethereum y estándares

- Ethereum: anclaje de digests mínimos, no almacenamiento de documentos ni memoria.
- EAS: attestations con schema y UID; una atestación es una declaración atribuible, no garantía automática de verdad.
- ERC-721: activo singular e individualizado.
- ERC-1155: clases/series con múltiples unidades.
- IPFS/Arweave u otro almacenamiento: solo tras definir disponibilidad, privacidad, borrado y persistencia; nunca subir datos personales o privados sin evaluación.
- No publicar claves, credenciales, prompts, conversaciones, datos personales ni documentos íntegros on-chain.

## 8. Seguridad y derechos

- No existe minteo por defecto.
- Ningún módulo se autoautoriza ni se atribuye derechos.
- Identidad distingue DECLARED, AUTHENTICATED, VERIFIED, REVOKED y UNKNOWN.
- Firmas futuras deben vincular principal, alcance, hash exacto, red, contrato, nonce, expiración y revocación.
- Custodia de claves requiere servicio independiente, separación de funciones y recuperación segura.
- Transferir un NFT no transfiere copyright, licencia, derechos comerciales, derechos morales ni control de CEUNIA salvo contrato legal expreso.
- Datos sensibles off-chain sujetos a minimización, consentimiento, retención y borrado.
- Hashes no prueban autoría, fecha histórica, originalidad ni veracidad.

## 9. Etheria Trust Ω v1

La implementación local de la capa de identidad y procedencia se documenta en [ETHERIA TRUST Ω v1.0](ETHERIA_TRUST_OMEGA_V1.md). Distingue DECLARED, AUTHENTICATED, VERIFIED, REVOKED y UNKNOWN; no permite elevar un registro por simple declaración. Los verificadores de firma y EAS son adaptadores externos obligatorios. El schema EAS está en borrador y no fue registrado.

## 10. Brechas pendientes

1. Adaptador autenticado Etheria Identity / Origin.
2. Esquemas EAS versionados, UID resolver y verificación de emisor/recipiente/revocación.
3. Contrato inteligente de anclaje auditado que emita el digest exacto.
4. Adaptador RPC con allowlist de redes y verificación contra fuentes independientes.
5. Firma segura, nonce, anti-replay, multisig/custodia y revocación.
6. Extender los adaptadores locales CER/Ω12/Ω13 con aislamiento por principal, consentimiento y procedencia autenticada antes de intercambiar datos reales.
7. Integración PA y política de publicación con autorización autenticada.
8. Pruebas de contrato, testnet, auditoría externa y runbook de recuperación.
9. Marco jurídico de titularidad, licencias, atribución y derechos de contribución.
10. Interfaz Etheria para explorar identidad, linaje, certificados y activos.

## 10. Pruebas locales

python -m unittest tests.test_meta_nft tests.test_ethereum_anchor -v

Las pruebas verifican preparación offline, integridad del manifiesto, adaptación CER, recálculo de cadena Ω12, validación de bundle Ω13, rechazo de manipulación, tipo de artefacto MetaNFT y compatibilidad del anclaje CER. No son prueba de minteo ni de operación on-chain.

## 11. Criterio de aceptación

La integración solo es operativa cuando cada transición tiene evidencia verificable, el actor está autenticado, PA fue atendido, la autorización humana está firmada y acotada, el contrato/evento se verificó independientemente y existe procedimiento de revocación/rollback. Hasta entonces, los activos permanecen preparados, no emitidos.
