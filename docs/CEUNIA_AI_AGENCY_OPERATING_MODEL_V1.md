# CEUNIA AI Agency — modelo operativo v1.0

**Fecha:** 21 de diciembre de 2026  
**Estado:** especificación operativa inicial; requiere validación técnica, comercial, jurídica y con clientes.  
**Titularidad conceptual:** CEUNIA.  
**Unidad:** CEUNIA AI Agency, unidad comercial y de prestación de servicios. Este documento no constituye creación de una persona jurídica.

## 1. Propósito

Diseñar, integrar, operar y mejorar soluciones de inteligencia artificial y automatización para organizaciones, con interoperabilidad, supervisión humana, trazabilidad y medición. La agencia convierte capacidades CEUNIA en servicios entregables y repetibles, sin confundir prototipos con productos productivos ni hipótesis con resultados demostrados.

**Propuesta de valor:** transformamos procesos mediante IA aplicada, integraciones modulares y mejora medible, manteniendo a las personas responsables de las decisiones relevantes.

## 2. Límites de identidad y arquitectura

- CEUNIA mantiene identidad, dirección conceptual y evolución propias.
- CEUNIA AI Agency es una unidad comercial del ecosistema, no una entidad legal presumida.
- CEUNIA Core aporta metodología y capacidades cuando estén implementadas y verificadas.
- CEUNIA Studio conserva su ciclo de producto y su interfaz; la agencia se integra mediante módulos y contratos explícitos.
- ONECLICK es un proyecto independiente. Puede interoperar mediante APIs y acuerdos, pero no queda absorbido por la agencia.
- INTER-IA es una línea de interoperabilidad, no una promesa de compatibilidad universal.
- Los datos de cada cliente permanecen separados por tenant/proyecto, con permisos y retención definidos.

## 3. Portafolio de servicios

### A. CEUNIA Coherence — diagnóstico de coherencia
**Cliente:** organizaciones con procesos, políticas, documentación o flujos fragmentados.  
**Alcance:** revisión de un proceso o conjunto documental delimitado; identificación de contradicciones, omisiones, duplicaciones, ambigüedades y dependencias.  
**Entregables:** mapa de proceso, matriz de hallazgos con evidencia, prioridades, recomendaciones y plan de corrección.  
**Exclusiones:** certificación legal, auditoría regulatoria formal o garantía de ausencia de errores.

### B. CEUNIA Intelligence — diagnóstico y hoja de ruta IA
**Alcance:** entrevistas, inventario de procesos, oportunidades, viabilidad, riesgos, dependencias y métricas.  
**Entregables:** diagnóstico ejecutivo, backlog priorizado, supuestos, estimación preliminar de coste/beneficio y plan de validación.  
**Exclusiones:** ROI garantizado o acceso a datos no autorizado.

### C. CEUNIA Automation — automatización supervisada
**Alcance:** un flujo acotado, reglas, integraciones aprobadas, pruebas, fallback y monitoreo.  
**Entregables:** mapa de flujo, implementación, pruebas, manual operativo y plan de reversión.  
**Exclusiones:** acciones irreversibles o transacciones sensibles sin autorización explícita.

### D. CEUNIA Agents — asistentes y agentes
**Alcance:** asistente delimitado por función, fuentes autorizadas, herramientas permitidas y escalamiento humano.  
**Entregables:** especificación, configuración, conjunto de pruebas, límites, guía de operación y evaluación.  
**Exclusiones:** agente autónomo general con permisos ilimitados.

### E. CEUNIA Integration — interoperabilidad
**Alcance:** integración de sistemas mediante API, webhooks, MCP u otros conectores aprobados.  
**Entregables:** contrato de integración, diagrama, pruebas de contrato, registro de errores y documentación de mantenimiento.  
**Exclusiones:** compatibilidad universal no probada.

### F. CEUNIA Audit & Evolution — evaluación continua
**Alcance:** línea de base, indicadores, trazabilidad de cambios, comparación de versiones y revisión periódica.  
**Entregables:** informe de evaluación, registro de evidencias, incidencias y backlog de mejora.  
**Exclusiones:** afirmar verdad o autoría solo por la presencia de un hash.

## 4. Flujo operativo estándar

1. **Recepción:** registrar necesidad, contacto institucional, objetivo y restricciones mínimas.
2. **Calificación:** comprobar ajuste, urgencia, patrocinador, disponibilidad de datos y presupuesto orientativo.
3. **Descubrimiento:** documentar proceso actual, usuarios, sistemas, excepciones y línea de base.
4. **Metaobservación:** buscar contradicciones, sesgos, riesgos, dependencias y oportunidades.
5. **Diseño:** comparar opciones, proveedores, coste total, riesgo, reversibilidad y mantenimiento.
6. **Punto Albedrío:** presentar opciones, evidencia, incertidumbres y consecuencias; obtener autorización humana antes de acciones relevantes.
7. **Implementación:** desarrollar en entorno controlado, con permisos mínimos, pruebas y rollback.
8. **Aceptación:** validar criterios acordados con el cliente y registrar pendientes.
9. **Operación:** monitorear calidad, coste, disponibilidad, errores y escalaciones.
10. **Aprendizaje:** evaluar resultados, registrar cambios y decidir iteración, pausa o retiro.

## 5. Punto Albedrío y matriz de autonomía

Punto Albedrío es una pausa de metaobservación y decisión, no un permiso implícito ni una capacidad de autoautorización.

| Nivel | Capacidad | Control obligatorio |
|---|---|---|
| A0 | Observación y análisis | Acceso autorizado a fuentes |
| A1 | Recomendación | Persona decide |
| A2 | Preparación de acciones | Confirmación antes de ejecutar |
| A3 | Ejecución acotada y reversible | Permisos limitados, logs y supervisión |
| A4 | Flujos rutinarios preaprobados | Límites, alertas, rollback y auditoría |
| A5 | No se habilita por defecto | Requiere evaluación formal específica y aprobación explícita |

Ningún nivel elimina la responsabilidad humana, los controles de seguridad o los términos del proveedor. Pagos, contratos, datos sensibles, cambios de permisos, publicaciones externas y acciones irreversibles requieren autorización específica.

## 6. Roles mínimos

- **Dirección General / titular del servicio:** estrategia, alcance, relación institucional y aprobación de compromisos.
- **Responsable de solución:** diseño técnico, arquitectura, estimación y calidad.
- **Responsable de implementación:** desarrollo, integración, pruebas y documentación.
- **Responsable de datos y seguridad:** permisos, clasificación, retención, incidentes y evaluación de riesgos.
- **Responsable de cuenta:** comunicación, alcance, aceptación y seguimiento.
- **Cliente:** dueño del proceso, aprobador de accesos, validador de resultados y responsable de sus decisiones de negocio.

En equipos pequeños una persona puede cubrir varios roles, pero las responsabilidades deben quedar explícitas.

## 7. Gestión de proyectos y entregables

Cada proyecto tendrá:
- identificador y cliente/tenant;
- objetivo y problema;
- alcance incluido y exclusiones;
- responsables y aprobadores;
- inventario de datos y sistemas;
- riesgos y controles;
- criterios de aceptación;
- línea de base e indicadores;
- presupuesto, supuestos y cambios;
- evidencias, versiones y decisiones;
- plan de soporte, reversión y cierre.

Los cambios de alcance se aprueban antes de ejecutarse y se registran con impacto en tiempo, coste y riesgo.

## 8. Indicadores

**Comerciales:** oportunidades calificadas, diagnósticos, propuestas, conversión, ciclo de venta, ingresos cobrados, coste de adquisición y margen de contribución.

**Entrega:** tiempo de ciclo, entregas aceptadas, desviación de alcance, defectos, retrabajo y cumplimiento de hitos.

**Tecnología:** disponibilidad, latencia, tasa de error, coste por tarea, consumo de tokens/API, fallbacks e incidentes.

**Valor cliente:** tiempo ahorrado medido, calidad, tasa de resolución, satisfacción, reducción de retrabajo y adopción.

**Gobierno:** cobertura de autorizaciones, eventos trazables, accesos revisados, retención aplicada y tiempo de respuesta a incidentes.

Cada KPI debe definir fórmula, fuente, frecuencia, propietario y limitaciones. No se informará ROI sin datos de coste y beneficio validados.

## 9. Seguridad, privacidad e IP

- Recopilar solo datos necesarios y con base/permiso adecuados.
- No usar datos de un cliente para otro ni para entrenamiento sin autorización expresa.
- Separar credenciales y secretos del código; utilizar gestores de secretos.
- Aplicar mínimo privilegio, MFA y revisión de accesos.
- Definir retención, eliminación, exportación y respuesta a incidentes contractualmente.
- Cifrar datos en tránsito y reposo cuando la infraestructura lo permita.
- Mantener entornos de desarrollo, prueba y producción separados.
- Registrar cambios y accesos sin almacenar secretos en logs.
- Acordar titularidad de entregables, licencias de terceros, componentes preexistentes y reutilización de conocimiento general.
- No prometer cumplimiento normativo sin análisis jurídico y técnico específico.

## 10. Modelo comercial

Fuentes de ingreso:
1. diagnóstico/consultoría con precio fijo y alcance acotado;
2. implementación por proyecto y hitos;
3. mantenimiento y monitoreo recurrente;
4. capacitación;
5. evaluación y mejora periódica.

La cotización se construye con horas estimadas, complejidad, licencias, consumo, infraestructura, soporte, riesgo y margen. Toda propuesta identifica moneda, impuestos, vigencia, pagos, exclusiones, propiedad intelectual y criterios de aceptación. No se publican tarifas hasta validar costes y disposición a pagar.

## 11. Puerta de entrada: Business Scanner

Business Scanner v0.1 es un prototipo local de priorización. No es todavía SaaS, no usa modelos externos, no calcula ROI, no persiste datos y no ejecuta automatizaciones. Su índice es una heurística inicial y debe calibrarse con casos de prueba. Se utiliza para estructurar conversaciones, nunca como decisión automática.

## 12. Puertas de madurez

- **P0 Concepto:** problema, hipótesis y alcance escritos.
- **P1 Prototipo:** demostración funcional, límites documentados.
- **P2 Piloto:** cliente de diseño, consentimiento, entorno controlado y criterios acordados.
- **P3 Producción:** seguridad, monitoreo, soporte, rollback, documentación y aceptación formal.
- **P4 Escalado:** evidencia repetida, economía unitaria, capacidad de soporte y gobierno probado.

No se avanza de nivel por calendario o entusiasmo; se avanza al superar evidencias y controles.

## 13. Plan inicial de 30/60/90 días

**Días 1–30**
- cerrar revisión de documentos y alcance del MVP;
- probar Business Scanner con datos sintéticos;
- entrevistar a tres organizaciones de diseño;
- elegir un proceso no sensible para piloto;
- definir plantilla de diagnóstico, propuesta y aceptación.

**Días 31–60**
- ejecutar un piloto acotado;
- medir línea de base y resultado;
- documentar fallos, costes y cambios;
- evaluar una integración real con permisos mínimos;
- decidir si el Scanner necesita backend o sigue siendo herramienta local.

**Días 61–90**
- cerrar caso de estudio solo con autorización del cliente;
- revisar economía unitaria y precio;
- estandarizar onboarding y soporte;
- decidir qué componentes se convierten en producto;
- publicar únicamente capacidades y resultados verificables.

## 14. Criterios de salida de un proyecto

Un proyecto se considera entregado cuando el cliente acepta los criterios acordados, recibe documentación, conoce limitaciones y riesgos, dispone de accesos y plan de soporte, y se registran pendientes. Se considera productivo solo cuando supera las puertas P3 correspondientes.

## 15. Registro de decisiones

Toda decisión significativa registra: ID, fecha, contexto, alternativas, evidencia, incertidumbre, riesgo, aprobador, decisión, acción autorizada y resultado observado. Los registros CER pueden aportar integridad y trazabilidad, pero no prueban por sí mismos la veracidad de cada afirmación.

---
**Documento vivo:** revisar al finalizar cada piloto o cuando cambien el alcance, las tecnologías, las condiciones regulatorias o la estrategia comercial.
