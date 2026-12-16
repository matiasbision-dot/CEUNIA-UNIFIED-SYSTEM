# CEUNIA Ω | Meta Provider Federation v1

**Estado:** catálogo de capacidades implementado y probado por CI; no equivale a conexiones autenticadas ni a acuerdos comerciales.

## Propósito

Unificar la descripción de proveedores detrás de contratos CEUNIA, conservando adaptadores reemplazables y el gobierno del núcleo. Los proveedores ofrecen capacidades; CEUNIA conserva clasificación de tareas, memoria autorizada, evaluación, trazabilidad, presupuestos y Punto Albedrío.

## Proveedores declarados

| Proveedor | Superficie declarada | Estado de esta entrega |
|---|---|---|
| OpenAI | Responses API, agentes y herramientas | Manifiesto |
| Microsoft | Graph, Power BI, Azure AI Foundry | Manifiesto |
| NVIDIA | NIM inference microservices | Manifiesto |
| Anthropic | Claude Messages API y tool use | Manifiesto |
| DeepSeek | API de chat y modelos | Manifiesto |
| Google | Gemini API y Vertex AI | Manifiesto |
| AWS | Bedrock Runtime | Manifiesto |
| GitHub | REST/GraphQL, Apps, Actions y webhooks | Manifiesto |
| Mercado Pago | Pagos, checkout, reembolsos y webhooks | Manifiesto |

## Qué aporta

- Identificadores tipados para proveedores.
- Catálogo explícito de operaciones y scopes.
- Separación de dominios CEUNIA Platform y ONECLICK.
- Clasificación de efectos externos e idempotencia.
- Entornos declarados y documentación oficial asociada.
- Pruebas que verifican cobertura, unicidad, documentación y ausencia de conexiones automáticas.

## Límites

Esta entrega amplía el catálogo y los contratos, no implementa clientes HTTP, OAuth, intercambio de tokens, almacenamiento de secretos, llamadas a modelos ni polling externo. El registro de ejecución por defecto permanece vacío: ningún proveedor se considera conectado por el mero hecho de figurar en el catálogo.

No se declara asociación, patrocinio, aprobación ni acceso concedido por ninguna empresa. Las credenciales deben configurarse fuera del repositorio, con permisos mínimos y rotación. Las operaciones con efectos externos requieren autorización independiente, límites de presupuesto, idempotencia y auditoría.

## Ruta de integración

1. Implementar adaptadores individuales con SDK/API oficiales y pruebas mock.
2. Validar esquemas, timeouts, límites de tasa, errores y redacción de datos.
3. Conectar primero un entorno sandbox o de desarrollo por proveedor.
4. Ejecutar pruebas comparativas bajo el mismo conjunto de tareas, presupuesto y criterios.
5. Habilitar tráfico real solo después de credenciales, scopes, privacidad, conciliación de costos y aprobación humana.

## Referencias oficiales

- OpenAI: https://developers.openai.com/api/docs/guides/migrate-to-responses
- Microsoft Foundry: https://learn.microsoft.com/azure/ai-foundry
- NVIDIA NIM: https://docs.api.nvidia.com/nim/docs/introduction
- Anthropic: https://platform.claude.com/docs/en/api/overview
- DeepSeek: https://api-docs.deepseek.com/
- Google Gemini: https://ai.google.dev/gemini-api/docs
- AWS Bedrock: https://docs.aws.amazon.com/bedrock/

**Criterio CEUNIA:** integrar capacidades sin transferir identidad, memoria completa ni autoridad del núcleo a un proveedor.
