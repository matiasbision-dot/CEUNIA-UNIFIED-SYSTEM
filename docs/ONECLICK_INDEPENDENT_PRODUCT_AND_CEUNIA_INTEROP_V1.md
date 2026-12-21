# OneClick — producto independiente e interoperabilidad con CEUNIA

**Versión:** 1.0 · **Estado:** especificación inicial + demo frontend · **Fecha:** 2026-12-21

## Decisión de arquitectura
OneClick conserva marca, experiencia, operación, datos y roadmap propios. CEUNIA puede proveer capacidades de orquestación, evaluación, trazabilidad o asistencia mediante contratos explícitos. La integración no fusiona identidades, no comparte datos por defecto y no concede permisos operativos implícitos.

## Experiencia de usuario
1. La persona describe una necesidad.
2. OneClick valida los datos mínimos y solicita una zona aproximada.
3. El sistema puede preparar candidatos según categoría, disponibilidad, distancia y reglas de confianza.
4. La persona revisa alcance, precio, identidad del prestador y condiciones.
5. Solo una confirmación explícita habilita una solicitud real.
6. La operación registra estado, consentimiento, incidencias y cierre.

## Límites de la demo publicada
La página `/oneclick/` es frontend estático. El formulario crea un resumen local en pantalla y permite copiarlo. No envía solicitudes, geolocaliza, contacta prestadores, procesa pagos, calcula distancias, reserva ni almacena datos. El precio de USD 1, la cobertura aproximada de 3 km y una cohorte inicial de hasta 100 participantes son hipótesis de piloto, no servicios o condiciones activas. No se cobra en la demo.

## Contrato de interoperabilidad propuesto
- **OneClick → CEUNIA:** evento mínimo de intención, categoría, zona general, nivel de urgencia y consentimiento aplicable.
- **CEUNIA → OneClick:** recomendaciones explicables, señales de riesgo, opciones ordenadas y estado de evaluación.
- **OneClick conserva:** identidad del usuario, relación con prestadores, precios, aceptación, pagos, despacho, soporte y resolución de disputas.
- **Punto Albedrío:** punto de revisión antes de acciones de impacto; recomienda avanzar, cambiar, esperar, consultar o abstenerse. No sustituye consentimiento ni autorización de OneClick.
- **Seguridad:** minimización de datos, autenticación de servicio, autorización por alcance, retención limitada, auditoría y protección contra repetición.
- **Fallo seguro:** si CEUNIA o un adaptador no responde, OneClick no despacha ni cobra; informa y ofrece reintento o canal humano.

## Próximas etapas
- **P0 — demo:** experiencia responsive, validación de formulario, confirmación visible y límites transparentes.
- **P1 — piloto supervisado:** backend, autenticación, consentimiento, registro de eventos, panel operador y flujo de incidencias.
- **P2 — red local:** alta y verificación de prestadores, disponibilidad, cobertura geográfica y reglas de asignación.
- **P3 — transacciones:** cotización previa, aceptación bilateral, pagos mediante proveedor habilitado, recibos y reembolsos.
- **P4 — interoperabilidad:** API versionada, adaptador CEUNIA, eventos firmados, observabilidad y pruebas de contrato.

## Criterios de aceptación para un piloto real
- Ningún despacho ni cobro sin confirmación explícita.
- Prestadores y condiciones verificables antes de aceptar.
- Registro auditable de consentimiento, cotización, aceptación, cambios y cierre.
- Cancelación, reclamo, soporte y mecanismo de reembolso definidos.
- Pruebas de privacidad, seguridad, accesibilidad y fallos de integración.
- Métricas de tiempo de respuesta, tasa de resolución, cancelaciones, incidentes y satisfacción; sin presentar estimaciones como resultados.
