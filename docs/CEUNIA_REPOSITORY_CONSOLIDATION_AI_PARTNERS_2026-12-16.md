# CEUNIA Ω | Consolidación de repositorios e integración con ecosistemas de IA

**Fecha:** 16 de diciembre de 2026  
**Estado:** plan de integración verificable; no implica fusiones ejecutadas ni alianzas comerciales aceptadas.  
**Propósito:** ordenar los repositorios CEUNIA y ampliar interoperabilidad con proveedores líderes de IA sin transferirles el gobierno del núcleo.

## 1. Decisión arquitectónica

CEUNIA tendrá un núcleo propio y una capa de adaptadores reemplazables. No se copiará indiscriminadamente código de proveedores ni se fusionarán repositorios externos completos dentro del núcleo.

La integración se realizará en este orden:

1. **Referencia y evaluación:** identificar repositorio, licencia, mantenimiento, dependencias, capacidades, riesgos y caso de uso.
2. **Adaptador aislado:** integrar mediante contrato versionado y pruebas de conformidad.
3. **Piloto sandbox:** comparar calidad, latencia, costo, seguridad, estabilidad y trazabilidad.
4. **Aprobación Punto Albedrío:** registrar recomendación, incertidumbre, permisos y aprobación humana.
5. **Integración al núcleo:** solo después de superar las pruebas y revisar licencias.
6. **Operación:** credenciales seguras, monitoreo, presupuesto, reversibilidad y responsable.

**Regla:** integrar capacidades no significa fusionar identidades, propiedad intelectual, datos, permisos ni cuentas.

## 2. Inventario inicial de repositorios CEUNIA

Inventario obtenido de los repositorios visibles en la cuenta GitHub conectada y de los README que pudieron leerse el 16-12-2026.

| Repositorio | Evidencia visible | Tratamiento recomendado | Estado |
|---|---|---|---|
| [CEUNIA-UNIFIED-SYSTEM](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM) | Repositorio principal, documentación, módulos, pruebas y workflows | Mantener como fuente principal de verdad | Principal |
| [Ceunia.-Core](https://github.com/matiasbision-dot/Ceunia.-Core) | README describe MVP de Router, Judge, Potercia/MetaPotercia y Memory | Auditar árbol, licencias, pruebas y diferencias; después integrar selectivamente como paquete/núcleo | Candidato prioritario |
| [ceunia-riaas](https://github.com/matiasbision-dot/ceunia-riaas) | README describe línea Risk Intelligence API; alcance conceptual y madurez por verificar | Mantener como servicio/módulo separado hasta contar con API, tests y contrato estables | Candidato de integración por adaptador |
| [Ceunia](https://github.com/matiasbision-dot/Ceunia) | README describe motor intradía 3-6-9 con datos sintéticos y límites explícitos de simulación | Preservar como laboratorio cuantitativo; integrar solo métricas/módulos genéricos tras auditoría financiera y de datos | Laboratorio aislado |
| [Ceunia_router](https://github.com/matiasbision-dot/Ceunia_router) | El repositorio aparece en el inventario de cuenta, pero no se pudo recuperar README.md mediante la API consultada | No inferir contenido. Inspección de archivos, permisos y licencia pendiente | Desconocido |

### 2.1 Política de consolidación

- No eliminar repositorios ni sobrescribir su historia.
- No hacer un merge masivo de repositorios heterogéneos.
- Mantener los repositorios originales como referencias históricas hasta verificar migración, tags, issues, releases y licencias.
- Preferir extracción de paquetes, adaptadores o integración por subtree con historia preservada, según el resultado de la auditoría.
- Mantener separados los experimentos financieros/sintéticos y cualquier dato de riesgo real.
- Cada módulo migrado debe incluir pruebas, documentación, propietario, versión y procedencia.
- La rama `main` solo recibe cambios después de revisión y CI satisfactorio.

## 3. Ecosistema de IA: matriz de integración

La siguiente matriz identifica tecnologías candidatas y el papel que podrían cumplir. **Candidato** no significa conexión activa, alianza, aprobación ni acceso concedido.

| Ecosistema | Capacidad a evaluar | Papel propuesto en CEUNIA | Prioridad |
|---|---|---|---|
| [OpenAI](https://developers.openai.com/api/docs/libraries) | SDKs, Responses API, Agents SDK, herramientas y tracing | Adaptador de modelos/agentes y benchmark de Punto Albedrío | P1 |
| [Microsoft Foundry / Azure AI](https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview) | Modelos, agentes, herramientas, evaluación y hosting | Despliegue empresarial, identidad y conectores Azure | P1 |
| [Anthropic](https://platform.claude.com/docs/en/cli-sdks-libraries/overview) | SDKs, Claude API y Agent SDK | Segundo proveedor de modelos/agentes y evaluación cruzada | P1 |
| [Google Gemini / Google Cloud](https://ai.google.dev/gemini-api/docs) | API de modelos y servicios cloud | Proveedor alternativo, multimodalidad y evaluación cruzada | P2 |
| [AWS Bedrock](https://docs.aws.amazon.com/bedrock/) | Acceso administrado a modelos de distintos proveedores | Despliegue multi-modelo y opciones empresariales | P2 |
| [Mistral](https://docs.mistral.ai/) | Modelos y API | Diversificación de proveedor y pruebas de costo/calidad | P2 |
| [Ollama](https://ollama.com/) | Inferencia local | Modo local, privacidad y continuidad offline | P2 |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Flujos con estado, checkpoints y recuperación | Orquestación opcional, sin sustituir las reglas CEUNIA | P1 |
| [CrewAI](https://docs.crewai.com/) | Equipos y tareas multiagente | Laboratorio comparativo de coordinación multiagente | P2 |

**Base documental:** OpenAI distingue SDK de aplicación y Agents SDK para orquestación; Microsoft Foundry documenta conectividad con OpenAI, Anthropic y otros proveedores; Anthropic mantiene SDKs y herramientas propias. La selección final debe hacerse por caso de uso y pruebas, no por marca.

## 4. Contrato común de adaptador

Cada proveedor deberá implementar una interfaz equivalente a:

- `provider_id` y `adapter_version`
- `capabilities()`: modelos, herramientas, modalidades y límites declarados.
- `healthcheck()`: disponibilidad sin efectos secundarios.
- `authorize(scopes)`: permisos mínimos y revocables.
- `invoke(request, context)`: solicitud tipada, presupuesto y timeout.
- `normalize_response(response)`: salida común con referencias al proveedor.
- `normalize_usage(response)`: tokens, costo, latencia y límites disponibles.
- `trace(event)`: identificador de correlación y procedencia.
- `revoke()`: desconexión y revocación segura.

Cada llamada debe registrar proveedor, versión de adaptador, modelo declarado, timestamp, latencia, uso/costo si está disponible, resultado, errores, nivel de evidencia y referencia de trazabilidad. No guardar claves, secretos ni datos sensibles innecesarios.

## 5. Gobierno CEUNIA sobre las integraciones

- **Punto Albedrío:** recomienda continuar, cambiar, esperar, pedir autorización o abstenerse; no concede permisos ni ejecuta acciones externas.
- **Metaobservación:** compara objetivo, entrada, salida, herramientas, handoffs, errores y resultado.
- **Memoria Viva / CER:** conserva eventos autorizados y procedencia, con exportación y controles de retención.
- **GUARDIÁN:** aplica controles de acceso, integridad, minimización y protección de secretos.
- **INTER-IA:** compara proveedores y agentes con tareas equivalentes y datos controlados.
- **Presupuesto:** límites por proyecto, proveedor, entorno y experimento.
- **Reversibilidad:** todo adaptador debe poder desactivarse sin dejar al núcleo inutilizable.

## 6. Pruebas comparativas obligatorias

Antes de elegir un proveedor o framework, ejecutar un conjunto común de tareas y semillas:

1. Calidad de resolución y exactitud.
2. Coherencia con instrucciones y contexto.
3. Calibración de incertidumbre y abstención apropiada.
4. Seguridad y resistencia a instrucciones maliciosas.
5. Latencia p50/p95 y tasa de error.
6. Costo por tarea resuelta, no solo costo por token.
7. Uso de herramientas, handoffs y recuperación.
8. Trazabilidad y completitud de eventos.
9. Portabilidad y costo de salida del proveedor.
10. Resultado con y sin Punto Albedrío, manteniendo condiciones comparables.

Los resultados negativos, neutros e inconclusos se conservan en el clúster de aprendizaje con sus condiciones; no se convierten en éxitos promocionales.

## 7. Secuencia ejecutiva

### Etapa A — Orden del GitHub
- README como portada y mapa de navegación.
- Catálogo de repositorios y estado real.
- Licencias, CONTRIBUTING, SECURITY y releases.
- Issues y PRs agrupados por dominio.
- CI como requisito para integrar.

### Etapa B — Consolidación interna
- Auditar Ceunia.-Core y Ceunia_router.
- Comparar módulos duplicados con el repositorio principal.
- Extraer Potercia/MetaPotercia, Router y Judge solo si el código y las pruebas lo justifican.
- Mantener RIAAS y el motor 3-6-9 aislados hasta que sus contratos estén definidos.

### Etapa C — Integraciones de IA
- OpenAI + Microsoft Foundry como primer par de adaptadores.
- Anthropic como tercer proveedor para evaluación cruzada.
- LangGraph y CrewAI en laboratorio comparativo, no como dependencias obligatorias del núcleo.
- Google, AWS, Mistral y Ollama como conectores posteriores según resultados.

### Etapa D — Publicación y alianzas
- Publicar releases reproducibles y demos.
- Preparar propuestas de colaboración por proveedor.
- Solicitar créditos/programas solo con requisitos y evidencias reales.
- No presentar propuestas, formularios o conversaciones como alianzas aceptadas.

## 8. Criterios de salida

La consolidación se considera lista cuando:
- existe un inventario completo con repositorio, licencia, rama, commits y responsable;
- cada módulo migrado conserva procedencia y pruebas;
- los adaptadores superan pruebas contractuales;
- los resultados comparativos pueden reproducirse;
- no hay secretos en el repositorio;
- las integraciones tienen autorización, límites y procedimiento de revocación;
- CI pasa en la rama propuesta;
- una persona responsable aprueba el cambio antes de incorporarlo a `main`.

## 9. Estado al publicar este plan

- Se verificaron cinco repositorios en la cuenta conectada.
- Se pudieron leer los README de cuatro; `Ceunia_router` requiere inspección adicional.
- No se ejecutó ninguna fusión de repositorios con empresas externas.
- No se confirma ninguna alianza, conexión API productiva ni acceso de partner.
- Este documento es un plan de trabajo y una matriz de evaluación, no una certificación de integraciones.

---

**CEUNIA Ω — integrar capacidades, preservar autonomía, medir la evolución.**


---

# Anexo de consolidación INTER-IA Ω v2
**Actualización:** 16 de diciembre de 2026  
**Rama de trabajo:** `docs/interia-symbiotic-integration-v2`  
**Propósito:** convertir el inventario inicial en un plan operativo, con límites verificables entre código existente, contratos, pruebas locales y conectores externos reales.

## 10. Inventario técnico verificado en el repositorio principal

Los siguientes artefactos fueron localizados en `main`. Su presencia confirma código o documentación en el repositorio; no confirma por sí sola conexión con los servicios externos.

| Artefacto | Función comprobable en el código | Madurez / límite |
|---|---|---|
| `ceunia_integrations/contracts.py` | Tipos de proveedor, dominio, entorno, permisos, grants, solicitudes, eventos y protocolo de adaptador; validación fail-closed | Contratos ejecutables; no contiene clientes API |
| `ceunia_integrations/registry.py` | Manifiestos declarativos para GitHub, OpenAI, Microsoft, Mercado Pago, NVIDIA, Anthropic, DeepSeek, Google y AWS | Catálogo; el registro runtime inicia vacío |
| `core/integrations/readiness.py` | Evalúa configuración, variables de entorno, scopes y evidencia de healthcheck | Diagnóstico de preparación; no prueba por sí solo una conexión real |
| `ceunia/integration/interia_protocol.py` | Broker local, agentes registrados, handoff y grants explícitos | Referencia in-process; sin transporte de red |
| `ceunia/integration/interia_transport.py` | Adaptadores MCP/A2A-shaped en memoria, hashes, idempotencia y controles temporales | Harness local; no es cliente/servidor MCP o A2A productivo |
| `ceunia/integration/interia_identity_audit.py` | Límite de identidad de solo lectura, interfaz de verificación y auditoría encadenada | Verificador y sink productivos deben inyectarse; sink incluido es volátil |
| `core/agents/enterprise_watch.py` | Perfiles y cadencias de observación para empresas, registro de evidencia y ledger SQLite | Motor local de perfiles/observaciones; no acredita vigilancia remota activa ni aceptación de proveedores |
| `docs/CEUNIA_OPENAI_RECIPROCAL_CONTRIBUTIONS_PROPOSAL_V1.md` | Propuesta de contribuciones técnicas recíprocas | Propuesta documental; no es acuerdo ni solicitud aceptada |
| `docs/CEUNIA_GLOBAL_PROVIDER_ADAPTERS_V1.md` | Arquitectura de adaptadores para NVIDIA, Anthropic, DeepSeek, Microsoft y Apple | Blueprint; validar correspondencia con implementación |
| `docs/CEUNIA_INTERIA_OMEGA2_TRANSPORT_CONFORMANCE.md` | Alcance, pruebas y exclusiones de Ω2 | Documentación de harness local |
| `docs/CEUNIA_INTERIA_OMEGA3_READONLY_IDENTITY_AUDIT.md` | Requisitos de identidad, auditoría y seguridad para lectura | Contrato de referencia; no acredita verificación criptográfica productiva |

### 10.1 Regla de madurez común

Toda capacidad debe llevar uno de estos estados, sin saltos semánticos:

- `IDEA`: hipótesis o propuesta.
- `SPECIFIED`: contrato o diseño documentado.
- `IMPLEMENTED_LOCAL`: código ejecutable local, sin conexión externa demostrada.
- `TESTED_LOCAL`: pruebas locales reproducibles superadas.
- `SANDBOX_CONNECTED`: endpoint real de sandbox conectado y evidencia registrada.
- `PROVIDER_VERIFIED`: prueba de aceptación específica del proveedor superada.
- `PRODUCTION_APPROVED`: revisión de seguridad, privacidad, costo, licencia y aprobación humana completadas.
- `PRODUCTION_ACTIVE`: operación productiva monitorizada y revocable.

No inferir un estado superior a partir de un README, un manifiesto, un nombre de workflow, un token presente o un PR fusionado.

## 11. Matriz de reciprocidad por proveedor

La integración se prioriza por contribución medible y beneficio mutuo, no por notoriedad de marca.

| Proveedor | CEUNIA puede aportar | Capacidad externa a evaluar | Primer entregable verificable | Prioridad |
|---|---|---|---|---|
| NVIDIA | Coordinación multiagente, PA previo a acciones, memoria de ejecución, trazas y evaluación | NeMo Agent Toolkit, NIM, CUDA-X y aceleración | Adaptador de inferencia NIM + benchmark reproducible de latencia/calidad/costo | P1 |
| OpenAI | Benchmark longitudinal, trazabilidad CER, evaluación de handoffs y PA | Responses API, Agents SDK, herramientas y MCP | Adaptador de solo inferencia en sandbox + conjunto de tareas PA/no-PA | P1 |
| Anthropic | Evaluación cruzada, reconciliación de desacuerdos y continuidad contextual | Claude API, tool use y Agent SDK | Adaptador Messages API + benchmark común con OpenAI | P1 |
| Microsoft | Contratos portables, gobierno de permisos y telemetría multiagente | Foundry, Azure, Entra y Graph | Prueba de identidad y lectura en sandbox | P1 |
| Google | Evaluación multimodal y selección de proveedor por tarea | Gemini API y Vertex AI | Adaptador de generación con medición comparable | P2 |
| AWS | Portabilidad y orquestación entre modelos | Bedrock y servicios de ejecución | Prueba de invocación Bedrock con límites de presupuesto | P2 |
| DeepSeek | Benchmark de costo/calidad y rutas alternativas | API de modelos | Prueba de compatibilidad y comparación controlada | P2 |
| Mistral | Evaluación de alternativas y despliegue portable | API y modelos abiertos | Adaptador y evaluación de tareas seleccionadas | P2 |
| Meta | Evaluación y coordinación de modelos abiertos | Llama y herramientas asociadas | Perfil de inferencia local/hosted y benchmark | P2 |
| xAI | Evaluación cruzada y contraste de respuestas | API y modelos disponibles | Perfil de proveedor sujeto a API y condiciones vigentes | P3 |
| IBM | Procedencia, control de procesos y evaluación empresarial | watsonx y APIs | Prueba de concepto empresarial acotada | P3 |
| Alibaba/Qwen | Portabilidad, evaluación y despliegue alternativo | Qwen y servicios asociados | Prueba de inferencia y benchmark | P3 |

Las prioridades son de planificación CEUNIA, no rankings de calidad ni evidencia de interés por parte de las empresas.

## 12. Proyecto prioritario NVIDIA

NVIDIA se mantiene como línea prioritaria por su posible aporte de infraestructura y herramientas para agentes e inferencia acelerada. El proyecto se divide en tres experimentos independientes:

### NVIDIA-A: NeMo Agent Toolkit

- Auditar primero el repositorio oficial, versión, licencia, dependencias y compatibilidad.
- Crear un adaptador experimental fuera del núcleo.
- Mapear trazas y métricas del toolkit al sobre de eventos CEUNIA.
- Comparar un flujo base con el mismo flujo coordinado/observado por CEUNIA.
- No afirmar integración oficial ni compatibilidad hasta pasar pruebas de versión y aceptación.

### NVIDIA-B: NIM

- Definir un adaptador HTTP/OpenAPI con endpoint configurable.
- Comenzar con `health` y lectura de metadatos cuando el endpoint lo permita.
- Habilitar inferencia sólo con credenciales de sandbox aportadas voluntariamente, scopes mínimos y presupuesto explícito.
- Registrar modelo, versión, latencia, errores, uso/costo disponible y hash de configuración.
- Mantener secretos fuera del repositorio, notebooks y logs.

### NVIDIA-C: CUDA / aceleración

- No introducir dependencia CUDA en CEUNIA Core.
- Medir la aceleración en un módulo opcional y reproducible.
- Comparar hardware, versión de driver, librerías, tamaño de lote, throughput, latencia p50/p95 y costo energético/monetario disponible.
- Mantener una ruta CPU o proveedor alternativo para evitar dependencia obligatoria.

**Criterio de éxito NVIDIA:** al menos un caso de uso reproducible debe mejorar una métrica acordada sin degradar seguridad, trazabilidad, portabilidad ni costo total. La integración no se considera exitosa por instalar un SDK o ejecutar una demo.

## 13. Fusión de repositorios: política de preservación

La consolidación interna y la colaboración con repositorios de terceros son procesos distintos.

### 13.1 Repositorios propios

Para `Ceunia.-Core`, `ceunia-riaas`, `Ceunia` y `Ceunia_router`:

1. Inventariar ramas, tags, releases, commits, issues, licencias y workflows.
2. Comparar archivos por contenido/hash, no sólo por nombre.
3. Identificar dependencias, duplicados, prototipos y código sin pruebas.
4. Ejecutar pruebas del repositorio de origen y del destino.
5. Migrar por paquete, subárbol o adaptador, preservando autores y commits cuando sea posible.
6. Mantener el repositorio original como referencia hasta verificar la migración.
7. Registrar ruta original, commit de origen, commit de destino, licencia, hash y resultado de pruebas.

### 13.2 Repositorios de proveedores

- No escribir en repositorios de NVIDIA, OpenAI, Anthropic u otros sin autorización y proceso de contribución aplicable.
- No copiar código propietario ni documentación no redistribuible.
- Preferir integración por SDK/API, adaptadores propios, ejemplos mínimos y contribuciones upstream pequeñas.
- Toda contribución upstream debe respetar licencia, CLA/DCO y reglas del proyecto receptor.
- Una contribución aceptada no equivale a partnership, financiación ni adopción de CEUNIA.

## 14. Benchmark común de reciprocidad

Cada proveedor se prueba con el mismo conjunto versionado de tareas, prompts, semillas, límites y criterios de evaluación.

Registrar por ejecución:

- `experiment_id`, `provider_id`, `model_id`, versión del adaptador y fecha UTC;
- versión del dataset y hash de configuración;
- condición base, condición CEUNIA y condición CEUNIA + PA;
- calidad evaluada, cumplimiento de instrucciones y tasa de error;
- calibración de incertidumbre, abstención y escalamiento;
- latencia p50/p95, disponibilidad y reintentos;
- tokens/uso, costo observado o `unknown` si no hay dato fiable;
- trazabilidad, integridad y completitud de eventos;
- evaluación de privacidad, seguridad y portabilidad;
- resultado: mejora, empate, regresión o inconcluso.

### 14.1 Beneficio en ambos sentidos

**Beneficio para CEUNIA:** calidad, capacidad, velocidad, menor costo, acceso a infraestructura, herramientas, distribución o financiación efectivamente concedida.

**Beneficio para el proveedor:** benchmark reproducible, adaptador mantenible, casos de uso, documentación, reporte de errores, contribución aceptada o mejora demostrable de interoperabilidad.

No asignar valor monetario a una colaboración hasta tener oferta, contrato, créditos efectivamente concedidos, uso medido o ingreso verificable.

## 15. Seguridad, consentimiento y economía de datos

- Ninguna clave, tarjeta, cuenta o permiso se solicita por defecto.
- No activar facturación, créditos pagos, uso de datos para entrenamiento ni recursos facturables sin autorización específica.
- El beneficio, costo máximo, scopes, retención, revocación y destinatario deben explicarse antes de pedir consentimiento.
- Comenzar con operaciones de lectura y sandbox.
- Mantener dominios separados: `CEUNIA_PLATFORM`, `ONECLICK` y `ECOSYSTEM_PARTNERS`.
- No reutilizar permisos entre dominios aunque el proveedor sea el mismo.
- Las llamadas de escritura, pagos, publicación, despliegue o borrado requieren autorización humana específica y controles idempotentes.
- Los registros conservan metadatos mínimos; secretos y payloads sensibles se almacenan fuera del ledger.

## 16. Backlog de ejecución y puertas de aceptación

| ID | Trabajo | Salida | Puerta de aceptación |
|---|---|---|---|
| INT-001 | Auditoría de repositorios propios | Inventario de ramas, commits, licencias, pruebas y diferencias | Ninguna migración sin procedencia |
| INT-002 | Consolidación de contratos | Una interfaz canónica y matriz de compatibilidad | Contratos versionados y tests |
| INT-003 | NVIDIA NeMo | Adaptador experimental y benchmark | Prueba reproducible con versión fijada |
| INT-004 | NVIDIA NIM | Healthcheck y llamada sandbox de inferencia | Evidencia de endpoint real y costo |
| INT-005 | OpenAI | Adaptador sandbox y benchmark PA/no-PA | Uso dentro de presupuesto aprobado |
| INT-006 | Anthropic | Adaptador sandbox y benchmark cruzado | Mismo dataset y rúbrica |
| INT-007 | Microsoft Foundry | Identidad y lectura sandbox | Scopes mínimos y revocación probada |
| INT-008 | MCP/A2A externo | Conector de red conforme a versión oficial | Suite externa y revisión de seguridad |
| INT-009 | Observabilidad | Panel de calidad, costo, latencia y fallos | Eventos correlacionados y auditables |
| INT-010 | Contribuciones upstream | PRs pequeños por proyecto | Licencia, CLA/DCO y aceptación del mantenedor |

**Orden recomendado:** INT-001 e INT-002 primero; INT-003 e INT-004 como piloto NVIDIA; INT-005 e INT-006 como benchmark multi-modelo. Ningún paso requiere comprar créditos o añadir una tarjeta para completar la documentación, los contratos o los tests locales.

## 17. Estado y límites de esta actualización

Esta actualización consolida documentación y criterios de trabajo. No crea credenciales, no llama APIs de proveedores, no activa servicios, no modifica repositorios de terceros y no acredita acuerdos comerciales. Las integraciones externas deben ascender de estado sólo mediante evidencia específica.

**Principio rector:** CEUNIA integra capacidades, preserva autonomía, comparte contribuciones con consentimiento y mide la reciprocidad antes de escalar.
