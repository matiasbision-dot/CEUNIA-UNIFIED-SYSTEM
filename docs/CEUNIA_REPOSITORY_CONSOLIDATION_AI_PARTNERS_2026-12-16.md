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
