# CEUNIA ONECLICK · Puente MISI-Ω Ω1

**Estado:** implementación local en rama de integración; pendiente revisión final y merge.  
**Módulo:** `ceunia/oneclick_gateway.py`  
**Flujo reutilizado:** `core/oneclick_flow.py`  
**Pruebas:** `tests/test_oneclick_misi_bridge.py`

## Propósito

Conectar la semántica de intención MISI-Ω con el flujo ONECLICK existente sin crear un segundo motor de pedidos ni confundir interpretación con autorización.

El adaptador recibe un `IntentContract`, verifica su integridad estructural y exige permisos locales explícitos. Si el contrato está incompleto o carece de permisos, falla de forma cerrada. Si cumple los requisitos, delega la preparación en `prepare_order`, que reutiliza el catálogo y las validaciones de producto, modalidad, destino, vigencia y presupuesto.

## Contrato mínimo

Permisos locales requeridos:

- `read_catalog_snapshot`
- `prepare_local_quote`

Estos permisos permiten consultar un snapshot local y preparar una propuesta revisable. No conceden permisos para enviar pedidos, reservar, pagar, acceder a datos personales adicionales ni llamar a proveedores.

Los permisos externos que aparezcan en un contrato no cambian esta frontera. La implementación fija `external_execution_authorized=False` y `execution_status=NOT_EXECUTED`.

## Flujo

```text
Expresión original
  → IntentContract MISI-Ω
  → validación estructural
  → comprobación de permisos locales
  → catálogo local vigente
  → resolución de producto y modalidad
  → preparación de cotización
  → propuesta revisable
  → decisión humana fuera de este adaptador
```

## Estados esperados

| Condición | Resultado |
|---|---|
| Contrato incompleto | `NOT_READY` |
| Permisos locales ausentes | `NOT_AUTHORIZED` |
| Intención ambigua o modalidad contradictoria | `NEEDS_CLARIFICATION` |
| Catálogo, producto o presupuesto no aptos | `CANNOT_PREPARE` u otro estado específico del flujo |
| Preparación local válida | `READY_FOR_REVIEW` |

El estado `READY_FOR_REVIEW` no significa pedido confirmado, reserva realizada ni pago efectuado.

## Pruebas

Ejecutar:

```bash
python -m unittest discover -s tests -p 'test_oneclick_misi_bridge.py' -v
python -m unittest discover -s tests -v
```

La suite específica cubre:

1. Contrato válido conectado al flujo existente.
2. Permisos locales ausentes.
3. Contrato incompleto.
4. Conflicto entre la modalidad solicitada y la modalidad suministrada.
5. Ausencia de confirmación, envío y pago.
6. Permisos externos declarados que no activan ejecución externa.

## Límites conocidos

- El catálogo es un snapshot local, no una fuente de disponibilidad en tiempo real.
- No existe en este adaptador un conector de proveedor productivo.
- No se persisten pedidos ni se despachan operaciones.
- No hay autorización de pagos ni tratamiento de credenciales.
- Las pruebas locales/CI no prueban conectividad comercial, disponibilidad real ni despliegue productivo.

## Siguiente gate de integración

1. Revisar el diff completo de la propuesta.
2. Ejecutar CI sobre el HEAD exacto, incluyendo la suite específica.
3. Integrar un proveedor únicamente cuando exista API/sandbox autorizado, credenciales gestionadas fuera del repositorio y contrato de permisos mínimo.
4. Añadir pruebas de contrato del proveedor, timeout, reintentos, idempotencia, conciliación y resultado incierto.
5. Desplegar primero en staging, con observabilidad, límites de presupuesto y rollback.
6. Exigir confirmación humana independiente para cualquier efecto externo.

**Criterio de cierre:** la cotización local puede considerarse implementada y probada dentro del alcance anterior cuando el CI del HEAD final esté verde. La operación externa seguirá clasificada como pendiente hasta demostrarla con un proveedor real autorizado.
