# CEUNIA Studio — Guion de demostración comercial

**Versión:** 1.0 · **Fecha:** 16-12-2026  
**Duración objetivo:** 8–10 minutos  
**Audiencia:** dueño/a de pyme, responsable operativo o gerente de comercio  
**Entorno:** prototipo público, un navegador y un dispositivo, datos ficticios.

## Objetivo de la demo

Demostrar un resultado concreto: convertir observaciones dispersas en un registro ordenado de hechos, evidencia, decisiones y trazabilidad exportable.

No presentar el producto como SaaS multiusuario, ERP, CRM, motor de agentes conectados, certificador legal ni plataforma transaccional.

## Preparación

1. Abrir https://matiasbision-dot.github.io/CEUNIA-UNIFIED-SYSTEM/studio/
2. Utilizar un perfil de navegador de demostración, sin información personal o de clientes.
3. Descargar y tener a mano `demo/CEUNIA_STUDIO_PILOT_SAMPLE.csv`.
4. Comprobar que el almacenamiento local está vacío o utilizar un perfil temporal.
5. Explicar que la sesión es una prueba y que los registros quedan en el dispositivo.

## Recorrido sugerido

### 0:00–1:00 — Problema y promesa

“Cuando aparece una excepción operativa, muchas veces queda repartida entre mensajes, planillas y memoria de las personas. CEUNIA Studio permite registrar qué pasó, qué evidencia existe y qué decisión se tomó, para poder reconstruir el caso.”

Pregunta de apertura: “¿Qué tipo de excepción les hace perder más tiempo: pedidos incompletos, diferencias de stock, reclamos o entregas?”

### 1:00–3:00 — Observar

1. Entrar en **01 · Observar**.
2. Importar el CSV sintético desde **03 · Evolution Audit** o cargar una observación manual.
3. Mostrar sujeto, dominio, detalle, confianza y tipo de evidencia.
4. Señalar el contador de eventos y la actividad reciente.

Mensaje clave: “Separamos lo observado de la interpretación. La confianza declarada no reemplaza la evidencia.”

### 3:00–5:00 — Punto Albedrío

1. Entrar en **02 · Punto Albedrío**.
2. Registrar una trayectoria ficticia: “Resolver la diferencia entre stock de planilla y conteo físico”.
3. Seleccionar iniciador humano, riesgo medio, evidencia parcial.
4. Elegir **esperar** o **cambiar**, y escribir el fundamento.
5. Explicar que PA registra una decisión explícita y no ejecuta cambios externos.

Mensaje clave: “Antes de actuar, evaluamos si corresponde continuar, cambiar, esperar, detener o conservar el estado.”

### 5:00–6:00 — INTER-IA

1. Entrar en **04 · INTER-IA**.
2. Registrar un agente ficticio de clasificación o validación.
3. Completar tarea y resultado sintéticos.

Mensaje obligatorio: “Esta pantalla registra una prueba de agente. Todavía no conecta ni coordina agentes externos.”

### 6:00–7:00 — Integridad y evidencia

1. Entrar en **03 · Evolution Audit**.
2. Ejecutar **Verificar cadena**.
3. Entrar en **06 · CER** y descargar el paquete.
4. Explicar el alcance: SHA-256 y enlace entre eventos permiten detectar alteraciones en la secuencia exportada, pero no acreditan por sí solos identidad, autoría, veracidad ni fecha confiable.

### 7:00–8:00 — ONECLICK

1. Entrar en **05 · OneClick**.
2. Crear una solicitud ficticia, por ejemplo “consulta de disponibilidad de un repuesto”.
3. Mostrar el mensaje que confirma que solo se guardó localmente.

Mensaje obligatorio: “No se envió a ningún comercio, no se confirmó disponibilidad y no se realizó un pago.”

### 8:00–10:00 — Diagnóstico y cierre

Preguntar:
- ¿Qué proceso elegirían para un piloto?
- ¿Qué dato o evidencia necesitan conservar?
- ¿Quién debería tomar la decisión y quién revisarla?
- ¿Cómo reconstruyen hoy una incidencia?
- ¿Qué mejora medible haría que el piloto valga la pena?

Cerrar proponiendo un piloto asistido de 10 días hábiles, con un proceso, un operador y datos sintéticos o anonimizados.

## Criterios de éxito de la demo

- El interlocutor identifica un proceso concreto.
- Puede describir el estado actual y el costo del problema.
- Acepta definir una línea base y una métrica de mejora.
- Existe un responsable interno dispuesto a participar.
- No se requieren datos sensibles ni integraciones productivas para la primera prueba.

## Respaldo y seguridad

- No ingresar datos reales de clientes, empleados, credenciales ni información comercial confidencial.
- Exportar JSON/CER al final de la sesión si se necesita conservar la demo.
- No limpiar el almacenamiento local hasta confirmar que el paquete exportado está guardado.
- Usar un perfil temporal para demostraciones externas.

## Objeciones frecuentes

**“¿Se conecta a nuestro sistema?”**  
Todavía no. El piloto puede trabajar con una muestra CSV anonimizada. Una integración se evalúa como etapa separada.

**“¿Los datos quedan guardados en la nube?”**  
No. La versión actual utiliza almacenamiento local del navegador.

**“¿El hash certifica que lo escribió esta persona?”**  
No. Es una verificación local de integridad de la cadena, no una certificación de identidad o autoría.

**“¿La IA toma decisiones?”**  
No. La persona registra la decisión PA. La herramienta no ejecuta acciones externas.

**“¿Qué pasa si borramos el navegador?”**  
Los datos locales pueden perderse. Por eso se debe exportar y custodiar el respaldo al finalizar cada sesión.

## Próximo paso comercial

Si hay encaje, enviar una propuesta de alcance cerrado con:
- proceso elegido;
- responsable del cliente;
- datos permitidos;
- línea base;
- entregables;
- precio y calendario;
- criterio de aceptación;
- límites y exclusiones.

No comenzar hasta que ambas partes acepten el alcance por escrito.