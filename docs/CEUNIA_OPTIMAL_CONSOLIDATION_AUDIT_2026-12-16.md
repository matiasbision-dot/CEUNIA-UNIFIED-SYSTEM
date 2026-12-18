# CEUNIA Ω — Auditoría de consolidación y fusiones óptimas

**Fecha de revisión:** 16 de diciembre de 2026  
**Base examinada:** ramas `main` de los repositorios propios visibles y PR #137/#138, ambos fusionados en `main` el 16 de diciembre de 2026.  
**Alcance:** inspección documental y de estructura publicada. No equivale a auditoría de seguridad, ejecución de tests ni revisión completa de cada historial.

## 1. Decisión ejecutiva

Mantener `CEUNIA-UNIFIED-SYSTEM` como repositorio canónico y plano de control. Consolidar capacidades mediante módulos, contratos y adaptadores, no mediante una fusión indiscriminada de repositorios.

La revisión confirma que el repositorio principal ya contiene:
- módulos ejecutables para intención, catálogo, propuestas, confirmación, persistencia, adaptadores de comercio, datos vivos, runtime, routing, memoria, evaluación y observabilidad;
- contratos e infraestructura de integración en `ceunia_integrations/`;
- pruebas específicas de catálogo, confirmación, conectores, economía de datos, adaptador comercial, flujo ONECLICK, runtime y contratos universales;
- especificaciones ya existentes para economía de datos, acceso a APIs y adaptador de comercio.

Por eso, las fusiones óptimas identificadas son principalmente **consolidación de gobierno y reutilización**, no copiar código de satélites.

## 2. Matriz de repositorios propios

| Repositorio | Evidencia estructural observada | Decisión recomendada | Prioridad |
|---|---|---|---|
| `CEUNIA-UNIFIED-SYSTEM` | Código modular, contratos, tests y documentos de producto/integración. Incluye `core/merchant_adapter.py`, `core/live_data.py`, `core/oneclick_flow.py`, `ceunia_integrations/` y pruebas asociadas. | **Canónico.** Mantener como fuente de verdad; integrar aquí cambios aprobados por PR. | P0 |
| `Ceunia.-Core` | README declara MVP; árbol pequeño. `ceunia/core.py` y `ceunia/router.py` tienen 1 byte cada uno; `api.py` y `memory.py` son mínimos; único módulo interno `metapotercia.py` de 232 bytes. | **No fusionar código ahora.** Conservar como registro/prototipo; extraer solo una futura implementación sustantiva y probada de MetaPotercia, si aparece. | P2 / condicionado |
| `Ceunia_router` | `app.py` tiene 1 byte; `requirements.txt` enumera dependencias, pero no se observa implementación del router. | **No fusionar.** Mantener en cuarentena de integración hasta recuperar código real, licencia, pruebas y procedencia. | P3 |
| `ceunia-riaas` | En la raíz revisada solo se observó README conceptual; no se encontró implementación de API en el árbol raíz. | **No fusionar código.** Mantener como línea de producto/investigación separada; promover a adaptador/servicio cuando exista API, contrato, tests y despliegue verificables. | P2 / condicionado |
| `Ceunia` | README identifica motor intradía 3-6-9 con datos sintéticos, modelos online y posición simulada; advierte que no es trading productivo. | **Mantener separado como laboratorio cuantitativo.** Compartir resultados reproducibles o librerías genéricas por PR, nunca mezclar el ejecutor experimental con el runtime comercial. | P1 / laboratorio |

## 3. Candidatos externos y estrategia de integración

| Candidato | Uso potencial | Estrategia óptima | Condición |
|---|---|---|---|
| AWS Voice/Chat Hotel Assistant | Referencia de voz, chat y herramientas MCP para Hospitality. | Adaptador o patrón arquitectónico; no adoptar todo el stack por defecto. | Revisión de dependencias, arquitectura, costos y privacidad. |
| TourMind Hotel Booking AI | Búsqueda, cotización y flujo de reserva hotelera. | Adaptador remoto/skill detrás del contrato de proveedor. | API, términos, autenticación, privacidad, disponibilidad regional y sandbox confirmados. |
| Telnyx Hotel Demo | Canales de voz y mensajería. | Referencia/adaptador de canal sustituible. | Verificar límites comerciales, seguridad y separar datos demo de inventario real. |
| Cycle Sync Guest Engagement | Mensajería omnicanal. | No incorporar código. | Licencia, autoría, dependencias y seguridad sin verificar. |

No se ha copiado código externo ni se ha declarado conectado ningún proveedor.

## 4. Arquitectura objetivo sin duplicación

- **ONECLICK:** punto único de acceso a proveedores y servicios externos. No asume la ejecución especializada de hoteles, gastronomía, transporte o comercios.
- **CEUNIA Ω:** inteligencia, coordinación, Metaobservación, evaluación, Punto Albedrío, memoria, gobierno y trazabilidad.
- **INTER-IA:** contratos y coordinación entre agentes, capacidades y proveedores.
- **Economía de datos:** reutilización autorizada, con propósito, minimización, vigencia, procedencia y revocación; evitar recaptura y duplicación, no comercializar datos personales por defecto.
- **Verticales (Hospitality, gastronomía y otras):** especialización de dominio y adaptadores reemplazables.
- **Proveedores:** fuentes de verdad de sus propios inventarios, tarifas, aceptación y cumplimiento.

## 5. Reglas de fusión

Una fusión de código solo avanza si:
1. la capacidad no existe ya en el núcleo o demuestra una mejora medible;
2. la procedencia y licencia son compatibles;
3. se fijan commit de origen y archivos exactos;
4. se comparan contratos, dependencias y superficies de permisos;
5. hay pruebas reproducibles que cubren el comportamiento nuevo y no regresión;
6. se conserva atribución y trazabilidad;
7. existe rollback y responsable de mantenimiento.

Si la capacidad ya existe, se prioriza integrar por contrato o retirar duplicación mediante PR específico. Si solo hay README o stubs, no se importa como implementación. Los resultados negativos, incompletos o no verificados se conservan en el registro interno de aprendizaje, sin presentarlos como logros.

## 6. Estado de PR #137

PR #137 agrega documentación de Hospitality y proveedores. Es útil como anexo de integración, pero **no es una fusión de código ni conecta proveedores**. Debe mantenerse separado de cambios de runtime. Antes de merge:
- comprobar que el plan remite a los contratos existentes en `ONECLICK-MERCHANT-ADAPTER-v0.1.md`, `ONECLICK-API-ACCESS-MAP.md` y `ALL-I-ONECLICK-DATA-ECONOMY.md`, evitando duplicar definiciones;
- ejecutar los quality gates documentales y revisar el diff final;
- mantener cualquier integración de proveedor en PRs independientes.

## 7. Próxima secuencia óptima

1. Congelar `main` como fuente canónica mientras se evalúan propuestas.
2. Usar PR #137 solo como documentación de Hospitality, referenciando contratos existentes.
3. Ejecutar tests del núcleo y establecer baseline CI.
4. Auditar implementaciones reales de los conectores en `core/integrations/` y `ceunia_integrations/`.
5. Elegir un proveedor hotelero y un caso de lectura/cotización, validar API y sandbox.
6. Construir un único adaptador conforme al contrato común y probarlo con datos sintéticos.
7. Abrir PR separado para el adaptador; no mezclarlo con cambios de producto o documentación.
8. Repetir el mismo patrón para gastronomía, bebidas, helados y demás categorías.

**Conclusión:** el mayor rendimiento inmediato proviene de fortalecer el núcleo que ya existe y conectarlo con proveedores autorizados. La consolidación debe reducir duplicación, superficie de riesgo y costo de mantenimiento, no aumentar el tamaño del repositorio por acumulación.
