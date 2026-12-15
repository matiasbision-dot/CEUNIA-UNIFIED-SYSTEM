# CEUNIA Ω | Blockchain & Ethereum CER anchoring v1

## Objetivo
Preparar la huella SHA-256 de cada bundle CER para un posible anclaje verificable en Ethereum. El CER permanece fuera de la cadena; solo se publica el digest y metadatos mínimos.

## Implementación
- ceunia/blockchain/ethereum_anchor.py prepara un manifiesto Ethereum-compatible.
- Valida hash CER de 32 bytes, chain ID, red y dirección opcional de contrato.
- Verifica campos básicos de un recibo exitoso cuando el operador proporciona el recibo.
- Produce hash determinista del manifiesto para control local.

## Límites
- No transmite transacciones, no conecta a RPC, no administra wallets ni claves privadas y no paga gas.
- El estado inicial es PREPARED_NOT_BROADCAST. Cambia solo tras envío autorizado y verificación del recibo.
- Un hash confirmado puede respaldar integridad/existencia desde el bloque, pero no prueba autoría, originalidad, veracidad ni reproducción científica.
- No publicar conversaciones, datos personales ni informes completos on-chain.
- Probar primero en Sepolia. Mainnet requiere revisión de contrato, estimación de gas, custodia segura y autorización explícita.

## Flujo
1. MetaCode genera CER y bundle_sha256.
2. Este módulo prepara el manifiesto.
3. Un operador revisa red, digest, contrato y costo.
4. Una wallet autorizada transmite la transacción.
5. Se conservan tx hash, chain ID, block number y block hash.
6. Se verifica recibo/evento y se vincula al CER original.

## Pruebas
python -m unittest tests.test_ethereum_anchor -v
Pruebas sintéticas locales; no constituyen transacción real ni auditoría de contrato.