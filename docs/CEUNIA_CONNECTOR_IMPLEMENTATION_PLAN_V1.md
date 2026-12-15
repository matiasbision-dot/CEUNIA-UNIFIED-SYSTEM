# CEUNIA Ω — Plan de implementación de conectores v1.0

**Estado:** contratos de software iniciales; no hay conectores externos activos en este cambio.  
**Rama:** `integration/ceunia-connector-contracts-v1`  
**Base:** PR #92, `integration/ceunia-ecosystem-connectors-v1`.

## Objetivo
Convertir la arquitectura de integraciones en contratos ejecutables y verificables para GitHub, OpenAI, Microsoft y Mercado Pago, sin almacenar credenciales ni realizar llamadas externas en esta fase.

## Qué incorpora esta fase
- Tipos comunes para proveedores, entornos, capacidades, grants, solicitudes, resultados y eventos.
- Validación fail-closed de proveedor, tenant, entorno, expiración, scopes, confirmación e idempotencia.
- Lista explícita de dominios autorizados por operación; las capacidades sin dominios permitidos se rechazan por defecto.
- Manifiestos de capacidades declaradas para los cuatro proveedores.
- Registro vacío por defecto: declarar un proveedor no significa que esté conectado.
- Pruebas automatizadas sin red, sin secretos y sin efectos externos.

## Orden de conexión real

1. **GitHub:** crear una GitHub App de CEUNIA con permisos mínimos, instalarla solo en el repositorio de prueba y comenzar en lectura. Añadir webhooks firmados y deduplicación después de validar la App.
2. **OpenAI:** crear un proyecto API dedicado, guardar `OPENAI_API_KEY` en un gestor de secretos y conectar primero una llamada de Responses API de bajo riesgo. Añadir Agents SDK, herramientas y trazas después de la prueba mínima.
3. **Microsoft:** registrar una aplicación en Microsoft Entra ID, comenzar con tenant de desarrollo y permisos Graph delegados de solo lectura. Añadir Teams, SharePoint, Outlook y Power BI únicamente cuando cada caso de uso esté aprobado.
4. **Mercado Pago:** crear credenciales de prueba, comenzar con Checkout/Orders API en sandbox, verificar webhooks y reconciliar el estado consultando la API. No activar producción hasta superar pruebas de duplicados, reintentos, timeout, rechazo y devolución.

## Variables de entorno previstas

Los nombres son referencias de configuración, no valores para compartir en el chat:
- `GITHUB_APP_ID`, `GITHUB_PRIVATE_KEY_REF`, `GITHUB_WEBHOOK_SECRET_REF`
- `OPENAI_API_KEY_REF`, `OPENAI_PROJECT_ID`
- `MICROSOFT_TENANT_ID`, `MICROSOFT_CLIENT_ID`, `MICROSOFT_CLIENT_SECRET_REF`
- `MERCADOPAGO_ACCESS_TOKEN_REF`, `MERCADOPAGO_WEBHOOK_SECRET_REF`

Los sufijos `_REF` indican referencias a un gestor de secretos. No se guardan tokens ni claves en GitHub, notebooks, Colab, archivos `.env` versionados ni registros. Para pruebas locales se usa un `.env` excluido de Git y nunca se pega el contenido de secretos en conversaciones.

## Puertas de Punto Albedrío

- Lectura y healthchecks: permitidos solo con grant vigente y scope mínimo.
- Escrituras en repositorios, correo, archivos, calendarios o sistemas externos: autorización y confirmación explícitas.
- Pagos, reembolsos y operaciones monetarias: confirmación del usuario sobre el importe, moneda, destinatario y operación exactos, más idempotencia y verificación posterior.
- Si la respuesta del proveedor es ambigua o se pierde el timeout, registrar estado `UNKNOWN` y reconciliar antes de reintentar.

## Criterios de aceptación
- Todos los contratos y pruebas corren sin red.
- Ningún manifiesto se interpreta como conexión activa.
- Ninguna operación con efectos externos pasa sin confirmación.
- Cada operación solo puede ejecutarse en los dominios declarados en su manifiesto; CEUNIA_PLATFORM no puede ejecutar operaciones de pago de ONECLICK.
- Los eventos deben usar un valor válido de `IntegrationDomain`, no una cadena arbitraria.
- Mercado Pago exige idempotencia para checkout y reembolso.
- Eventos exigen timestamps con zona horaria, procedencia, hash y correlación.
- Credenciales nunca aparecen en código, commits o logs.

## Próxima fase
Implementar primero el adaptador de lectura de GitHub y la llamada mínima a OpenAI, cada uno con credenciales configuradas en el entorno del usuario. Microsoft Graph y Mercado Pago sandbox siguen inmediatamente después, sin bloquear el diseño común.


## Validación automatizada de conectores

El workflow `.github/workflows/connector-contract-tests.yml` ejecuta compilación del paquete y las suites `test_connector_contracts.py` y `test_cost_controls.py` para PR dirigidas a `fix/connector-domain-budget-guards-v1`. Esta cobertura es local y sin red: no valida credenciales, disponibilidad de proveedores ni operaciones externas. La PR debe permanecer en borrador hasta que GitHub Actions complete con éxito y se revise el resultado.
