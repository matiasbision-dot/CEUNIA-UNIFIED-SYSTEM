# CEUNIA Ω | Blockchain & Ethereum CER anchoring v1

## Objetivo
Preparar la huella SHA-256 de cada bundle CER para un posible anclaje verificable en Ethereum. El CER permanece fuera de la cadena; solo se publica el digest y metadatos mínimos.

## Implementación
- `ceunia/blockchain/ethereum_anchor.py` prepara un manifiesto compatible con Ethereum.
- Valida el digest CER de 32 bytes, chain ID, red y dirección opcional de contrato.
- Comprueba campos básicos de un recibo suministrado por el operador.
- Produce un hash determinista del manifiesto para control local.

## Límites y seguridad
- No transmite transacciones, no conecta a RPC, no administra wallets ni claves privadas y no paga gas.
- El estado inicial es `PREPARED_NOT_BROADCAST`.
- Un recibo suministrado se valida estructuralmente, pero esta función no autentica el nodo ni demuestra que el evento on-chain contenga el digest esperado.
- Un hash confirmado puede respaldar integridad/existencia desde el bloque, pero no prueba autoría, originalidad, veracidad ni reproducción científica.
- No publicar conversaciones, datos personales ni informes completos on-chain.
- Probar primero en Sepolia. Mainnet requiere revisión de contrato, estimación de gas, custodia segura y autorización explícita.

## Flujo operativo propuesto
1. MetaCode genera CER y `bundle_sha256`.
2. Este módulo prepara el manifiesto offline.
3. Un operador revisa red, digest, contrato y costo.
4. Una wallet autorizada transmite la transacción mediante un proceso separado.
5. Se conservan tx hash, chain ID, block number y block hash.
6. Un verificador independiente confirma el recibo y el evento del contrato, incluyendo el digest esperado.
7. El CER conserva el vínculo al comprobante externo.

## Pruebas
```bash
python -m unittest tests.test_ethereum_anchor -v
```

Las pruebas sintéticas no constituyen una transacción real ni una auditoría de contrato.
