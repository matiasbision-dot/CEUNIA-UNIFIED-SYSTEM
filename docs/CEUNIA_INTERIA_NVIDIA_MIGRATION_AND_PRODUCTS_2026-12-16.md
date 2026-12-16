# CEUNIA INTER-IA Ω — NVIDIA migration, interoperability and product opportunities

**Fecha:** 16 de diciembre de 2026  
**Dominio:** CEUNIA_PLATFORM / INTER-IA / FÉNIX Ω  
**Estado:** arquitectura y prototipo local; integración externa y alianzas comerciales no confirmadas.

## 1. Hallazgo de ciclo de vida que cambia la hoja de ruta

NVIDIA anunció que **NeMo Agent Toolkit fue deprecado en octubre de 2026 y alcanzó fin de vida al cierre de 2026**. Por tanto, CEUNIA no debe construir una dependencia nueva de largo plazo sobre NAT. El trabajo existente se conserva como referencia histórica y laboratorio de compatibilidad, sujeto a auditoría de versión, licencia y reproducibilidad.

La documentación de migración de NVIDIA distribuye las capacidades entre tres proyectos:

- **NeMo Relay:** instrumentación de llamadas LLM/herramientas, middleware, scopes, eventos, políticas y observabilidad. No es el orquestador que decide el próximo agente o paso.
- **NeMo Fabric:** interfaz común para ejecutar harnesses y agentes personalizados mediante adaptadores, con configuración, validación, resultados y telemetría.
- **NeMo Helix:** workflows de evaluación, optimización y hardening de agentes mediante CLI, APIs y SDK.

Fuentes oficiales consultadas el 16-12-2026:
- https://docs.nvidia.com/nemo/agent-toolkit/latest/resources/migration-guide.html
- https://docs.nvidia.com/nemo/relay/
- https://docs.nvidia.com/nemo/fabric/
- https://docs.nvidia.com/nemo-helix/

**Decisión CEUNIA:** mantener el orquestador, el gobierno y la memoria evolutiva en CEUNIA. Evaluar Relay, Fabric y Helix como componentes intercambiables y especializados, no como sustitutos del núcleo.

## 2. Separación de piezas NVIDIA

| Pieza | Función | Estado CEUNIA | Próximo gate |
|---|---|---|---|
| NVIDIA NIM adapter | Acceso API a modelos servidos por NIM | Cliente opt-in en repositorio; pruebas locales/mock conocidas; conexión viva no acreditada | Sandbox autorizado, modelo, endpoint, credenciales y presupuesto |
| NeMo Agent Toolkit | Toolkit de agentes legado | En retirada; no iniciar dependencia nueva | Preservar versión, licencia y casos reproducibles |
| NeMo Relay | Instrumentación, middleware y gobierno runtime | Candidato de integración | Spike sin datos sensibles; validar eventos, políticas y exportación |
| NeMo Fabric | Ejecución de harnesses/agentes mediante adaptadores | Candidato de integración | Validar adaptador concreto, entorno y compatibilidad |
| NeMo Helix | Evaluación, optimización y hardening | Candidato de integración | Ejecutar benchmark reproducible y comparar con baseline CEUNIA |

NIM y NeMo son líneas diferentes: NIM sirve modelos; Relay instrumenta ejecución; Fabric ejecuta harnesses; Helix evalúa y optimiza. No se debe inferir que una conexión NIM implica integración con el resto del stack NVIDIA.

## 3. Arquitectura objetivo

`Canal / Producto → CEUNIA API → Identidad + Consentimiento → Punto Albedrío → Orquestador INTER-IA → Adaptador → Modelo / Agente / Herramienta`

Capas transversales:

- **Metaobservación:** registra objetivo, contexto permitido, alternativa seleccionada, resultado y desviaciones.
- **CER / Evolution Ledger:** huella de versión, proveedor, modelo, tiempos, uso/costo disponible, hashes, aprobación y resultado.
- **GUARDIÁN:** mínimo privilegio, gestión de secretos, límites de gasto, allowlists y revocación.
- **Memoria Viva:** persistencia selectiva y autorizada; no almacenar prompts sensibles por defecto.
- **FÉNIX Ω:** preservación, compatibilidad y migración de capacidades con procedencia.
- **Punto Albedrío:** recomienda continuar, cambiar, esperar o abstenerse. No concede permisos ni ejecuta acciones externas por sí solo.

El módulo `ceunia_integrations/meta_orchestrator.py` es un primer contrato experimental: evalúa adaptadores configurados sin llamadas de red y exige `approved=True` para invocar el proveedor seleccionado. No es todavía un servicio desplegado ni un router de producción.

## 4. Interoperabilidad y fusiones selectivas

### Integrar capacidades
- Modelos: NIM, OpenAI, Azure AI, Anthropic, Gemini, AWS Bedrock, Mistral y Ollama, mediante adaptadores separados.
- Agentes/harnesses: NeMo Fabric, OpenAI Agents SDK, Microsoft Agent Framework y LangGraph, tras pruebas de compatibilidad.
- Herramientas: MCP y APIs tipadas, con permisos y scopes separados.
- Observabilidad: Relay y/o OpenTelemetry, con exportación normalizada.
- Evaluación: Helix y harnesses CEUNIA con datasets, semillas y criterios controlados.

### Consolidar repositorios CEUNIA
- Mantener `CEUNIA-UNIFIED-SYSTEM` como fuente principal de verdad.
- Auditar `Ceunia.-Core`, `ceunia-riaas`, `Ceunia` y `Ceunia_router` antes de migrar.
- Extraer paquetes y adaptadores con historia y atribución; no hacer merge masivo ni borrar repositorios de origen.
- Preservar laboratorios financieros y datos sintéticos separados del núcleo operacional.
- Toda migración requiere licencia, SBOM, pruebas, procedencia, responsable y rollback.

### Regla de fusión
Se fusionan interfaces, capacidades compatibles y estándares de evidencia. No se fusionan automáticamente identidades, marcas, cuentas, propiedad intelectual, datos, secretos, permisos ni obligaciones contractuales.

## 5. Cartera de oportunidades monetizables

| Producto / servicio | Cliente inicial | Entregable vendible | Modelo comercial inicial |
|---|---|---|---|
| **INTER-IA Control Plane** | PYMEs y equipos con varias herramientas/modelos | Enrutamiento multi-proveedor, políticas, aprobación y trazabilidad | Piloto pago + abono mensual |
| **FÉNIX Audit & Recovery** | Empresas con agentes, automatizaciones o sistemas heredados | Inventario, procedencia, pruebas, riesgos y plan de continuidad | Diagnóstico fijo + implementación |
| **FÉNIX Bridge** | Equipos que migran entre frameworks/proveedores | Adaptadores, compatibilidad y migración verificable | Proyecto por alcance |
| **CEUNIA Afterlights** | Eventos, espacios culturales y experiencias híbridas | Analítica agregada de señales de actividad/ritmo y visualización | Instalación piloto + licencia/servicio |
| **METALEXICON Ω** | Innovación, I+D, educación y equipos de producto | Detección de huecos terminológicos, neologismos candidatos y revisión humana | Suscripción de investigación / workshops |
| **ONECLICK** | Comercios y servicios locales | Flujo de intención, cotización, confirmación y operación | Comisión/abono, con pagos reales solo tras integración y autorización |

No se declaran ventas, clientes, alianzas ni servicios productivos por la existencia de estos diseños. Cada producto debe pasar por entrevistas, piloto, disposición a pagar y métricas de retención/margen.

## 6. Piloto comercial recomendado: INTER-IA para PYMEs

**Problema:** una empresa utiliza varios modelos, documentos y herramientas, pero carece de un registro comparable de calidad, coste, permisos y resultados.

**Oferta inicial de 2 a 4 semanas:**
1. Relevar un flujo empresarial acotado.
2. Conectar dos proveedores o un proveedor y un modelo local, en sandbox autorizado.
3. Definir tres tareas y un conjunto de evaluación acordado.
4. Comparar calidad, latencia, costo por tarea resuelta, tasa de error y necesidad de intervención humana.
5. Entregar dashboard/informe, trazas CER y recomendación de arquitectura.

**Límites:** no usar datos personales o confidenciales sin base legal, contrato y controles; no activar acciones de negocio automáticamente; presupuesto y aprobación humana obligatorios.

**Métricas de aceptación:** calidad de tarea, costo por resultado aceptado, latencia p50/p95, tasa de abstención correcta, fallos, trazabilidad completa y horas humanas ahorradas. No prometer ahorros antes de medirlos.

## 7. Secuencia de ejecución

1. **Preservar:** inventario y hash del toolkit legado, adaptador NIM y notebooks experimentales.
2. **Probar:** ejecutar NIM sandbox autorizado y registrar versión, modelo, coste, latencia y errores.
3. **Instrumentar:** spike Relay para trazas/políticas, sin ceder la orquestación CEUNIA.
4. **Ejecutar:** evaluar un harness concreto mediante Fabric.
5. **Optimizar:** comparar Helix con el benchmark CEUNIA.
6. **Empaquetar:** piloto INTER-IA y FÉNIX con propuesta, alcance, precio, SLA y criterios de salida.
7. **Escalar:** solo después de evidencia, permisos, seguridad, soporte y economía unitaria positiva.

## 8. Criterios de madurez

- `DESIGNED`: arquitectura documentada.
- `LOCAL_TESTED`: pruebas locales/mocks superadas.
- `SANDBOX_CONNECTED`: endpoint externo autorizado y llamada real reproducible.
- `PILOT_ACCEPTED`: cliente/usuario piloto acepta criterios y resultados.
- `PRODUCTION_READY`: seguridad, soporte, monitoreo, costos, rollback y contrato aprobados.

El estado no se eleva por documentación, presencia de un adaptador o ejecución sintética. Toda transición exige evidencia adjunta.

## 9. Decisión de Punto Albedrío

**Recomendación:** continuar con un piloto acotado y reversible; no comprometerse todavía con una fusión de repositorios externos ni con una alianza NVIDIA no confirmada. La prioridad es demostrar una integración útil, medible y cobrable, preservando el núcleo CEUNIA y la independencia del proyecto.
