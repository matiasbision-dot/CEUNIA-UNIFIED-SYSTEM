# CEUNIA AVATAR Ω — Club Social Albedrío en Realidad Mixta

**Versión:** 1.0  
**Estado:** especificación + contrato funcional inicial; no es un servicio desplegado.  
**Dominio:** CEUNIA_PLATFORM / Club Social Albedrío.  
**Relación:** amplía `CLUB-ALBEDRIO-SOCIAL-ROBOT-FAMILY-ONECLICK.md` sin reemplazarlo.

## 1. Propósito

Club Social Albedrío Ω es un entorno de coexistencia entre personas, representaciones digitales y agentes tecnológicos. Integra presencia física, virtual e híbrida para habilitar encuentro, recreación, cultura, aprendizaje, colaboración y, cuando exista consentimiento específico, oportunidades productivas mediante OneClick.

La neogénesis social no se programa como un resultado predeterminado. CEUNIA ofrece condiciones, herramientas y reglas de convivencia para que las relaciones y actividades puedan emerger de las decisiones de sus participantes.

## 2. Modelo de presencia e identidad

Se distinguen cinco clases, que no deben confundirse:

| Clase | Significado | Representación transparente |
|---|---|---|
| HUMAN | Persona humana participante | Persona |
| HUMAN_AVATAR | Avatar digital controlado por una persona | Avatar humano, con vínculo de control declarado |
| TECHNOLOGICAL_AGENT | Agente de IA o software | Agente tecnológico, con proveedor/modelo y responsable |
| HYBRID_PRESENCE | Sesión que combina presencia física y digital de una persona | Presencia híbrida |
| ORGANIZATION | Club, comercio, equipo o entidad | Organización |

Un avatar humano es una representación de una persona, no una segunda persona independiente. Un agente tecnológico no se presenta como humano. Una identidad híbrida describe una modalidad de presencia, no una nueva especie ni una afirmación de conciencia.

Cada identidad declara su tipo, responsable/controlador cuando corresponda, origen, capacidades y límites. La verificación de una cuenta no equivale a verificar la identidad civil de una persona, salvo que exista un procedimiento independiente, necesario y autorizado.

## 3. Modos de presencia

- **PHYSICAL:** la persona participa en un espacio físico.
- **VIRTUAL:** participa mediante interfaz o avatar digital.
- **MIXED:** alterna o combina presencia física y virtual en una sesión.

La presencia puede cambiar durante una actividad. El cambio de modalidad no debe ampliar automáticamente permisos, visibilidad, captura de datos o capacidad de actuación.

## 4. Espacios del Club

1. **Encuentro:** salas, plazas, grupos por interés y conversación.
2. **Recreación:** baile, música, juegos, deportes físicos o virtuales y experiencias audiovisuales.
3. **Cultura y expresión:** arte, creación, idiomas, performance y exploración sensorial.
4. **Aprendizaje:** laboratorios, mentoría, desafíos y feedback contextual.
5. **Colaboración:** equipos y proyectos voluntarios.
6. **Trabajo OneClick:** oportunidades laborales y comerciales con consentimiento y acuerdos independientes.

Los espacios recreativos no son embudos comerciales. No se exige convertir una amistad, conversación, baile o actividad lúdica en una oportunidad laboral.

## 5. Principio de consentimiento por capas

Los permisos se solicitan por finalidad, de forma granular, revocable y comprensible:

- presencia en el espacio;
- visibilidad del perfil o avatar;
- posibilidad de ser encontrado;
- contacto directo;
- colaboración no comercial;
- invitaciones a oportunidades OneClick;
- retención de memoria o historial compartido;
- uso de voz, imagen, movimiento o sensores, cuando la experiencia realmente lo requiera.

Aceptar una finalidad no implica aceptar las demás. La participación social no concede consentimiento para contacto, seguimiento, entrenamiento de modelos, publicidad, captura biométrica ni trabajo remunerado.

La revocación debe detener usos futuros y activar la política de eliminación o retención aplicable, sin prometer borrar copias que deban conservarse por obligación legal debidamente identificada.

## 6. Frontera social → productiva

Flujo permitido:

`Encuentro → Interés compartido → Invitación opcional → Consentimiento específico → Propuesta OneClick → Aceptación de las partes → Ejecución autorizada`

- Un vínculo social no se convierte automáticamente en lead, contrato o relación laboral.
- CEUNIA puede sugerir compatibilidades solo dentro de los permisos y preferencias declarados.
- Una invitación no equivale a una oferta aceptada.
- Precio, alcance, plazo, identidad del operador, condiciones y pagos se muestran antes de aceptar.
- Acciones financieras, contractuales o irreversibles requieren autorización explícita y controles propios de OneClick.
- Los agentes pueden asistir, recomendar y coordinar dentro de permisos; no pueden inventar consentimiento ni comprometer a una persona.

## 7. Arquitectura de referencia

`Identity Registry → Presence Gateway → Club Spaces / Social Graph → Consent & Policy Engine → CEUNIA Metaorchestrator`

Capas transversales:
- **Avatar Registry:** vínculo de control, procedencia, versión y capacidades declaradas.
- **Presence Gateway:** modalidad física, virtual o mixta, con exposición mínima de ubicación.
- **Consent & Policy Engine:** permisos granulares, finalidad, vencimiento y revocación.
- **Social Graph:** conexiones y grupos que los participantes deciden establecer.
- **INTER-IA:** colaboración entre agentes identificados y con tareas delimitadas.
- **Punto Albedrío:** recomienda proceder, esperar, solicitar autorización o abstenerse.
- **Memoria Viva / CER:** registra eventos mínimos, permisos, decisiones y cambios autorizados.
- **OneClick Work Layer:** ofertas, acuerdos, entregables y pagos con autorizaciones separadas.
- **AFECTIA-Ω / METASENTIMIENTO Ω:** observabilidad funcional de calidad de interacción; no inferencia de emociones internas ni prueba de experiencia subjetiva.

## 8. Contrato de datos mínimo

Una identidad digital necesita como mínimo:
- `entity_id`: identificador seudónimo estable dentro del tenant;
- `entity_kind`: tipo explícito;
- `display_label`: etiqueta visible que no induce a confusión;
- `controller_id`: referencia al controlador/responsable cuando aplique;
- `declared_origin`: procedencia declarada;
- `control_mode`: humano, agente o compartido;
- `capabilities`: capacidades declaradas y verificadas por separado;
- `status`: activa, pausada, suspendida o revocada.

Una participación necesita:
- `entity_id`, `space_id`, `presence_mode`;
- permisos específicos y estado de revocación;
- marca temporal y versión de política.

No almacenar por defecto documentos de identidad, geolocalización precisa, plantillas biométricas, audio/video continuo, conversaciones privadas ni mapas de relaciones completos. Preferir identificadores seudónimos, datos de sesión efímeros y agregados con umbral de privacidad.

## 9. Seguridad, convivencia y derechos

1. Identidad y naturaleza del participante claramente indicadas.
2. Control de avatar y agente visible y revocable.
3. Protección contra suplantación, acoso, spam, grooming, fraude y manipulación.
4. Bloqueo, denuncia, moderación, apelación y salida accesibles.
5. Privacidad por defecto, minimización y límites de retención.
6. Accesibilidad para participantes con diferentes dispositivos y capacidades.
7. No inferir edad, salud, emoción, identidad sensible o consentimiento desde apariencia o comportamiento.
8. No usar reconocimiento biométrico o captura persistente como requisito general de pertenencia.
9. Separar reputación social de reputación profesional; no crear un puntaje universal de valor humano.
10. Mantener salvaguardas proporcionadas para menores; los primeros pilotos deben ser para adultos hasta que exista un marco específico y validado.

## 10. Neogénesis social: ciclo de aprendizaje

`Estado → Encuentro → Interacción voluntaria → Posibilidad emergente → Punto Albedrío → Decisión de participantes → Experiencia → Feedback autorizado → Aprendizaje → Nueva posibilidad`

CEUNIA puede observar patrones agregados y voluntariamente compartidos para mejorar espacios y herramientas. No debe inferir intimidad, compatibilidad afectiva, deseo, vulnerabilidad o intención comercial a partir de señales indirectas.

## 11. Métricas equilibradas

- calidad y accesibilidad de los encuentros;
- participación voluntaria y retorno elegido;
- actividades recreativas y culturales completadas;
- colaboraciones iniciadas y finalizadas con acuerdo;
- invitaciones OneClick aceptadas/rechazadas sin penalización;
- utilidad del feedback;
- incidentes de suplantación, acoso y privacidad;
- solicitudes de revocación atendidas;
- latencia, disponibilidad y costo operativo;
- distribución de valor entre participantes.

No optimizar solamente tiempo de pantalla, cantidad de contactos, publicaciones o transacciones.

## 12. Ruta de implementación

| Etapa | Entregable | Criterio de salida |
|---|---|---|
| 0 | Modelo de identidad, presencia y permisos | Contratos y pruebas unitarias |
| 1 | Sandbox de perfiles, avatares y salas | Etiquetado correcto, control y revocación |
| 2 | Encuentros y actividades mixtas | Accesibilidad, moderación y privacidad |
| 3 | Grupos, proyectos y colaboración INTER-IA | Consentimiento y trazabilidad |
| 4 | Invitación voluntaria a OneClick | Consentimiento separado y aceptación explícita |
| 5 | Piloto físico-virtual limitado | Auditoría de seguridad, operación y valor |

## 13. Estado y límites

Esta versión establece arquitectura, vocabulario, reglas y un contrato funcional inicial. La implementación Python asociada es un núcleo de dominio sin servidor, interfaz 3D/XR, autenticación, almacenamiento de perfiles, sensores ni pagos conectados. No existe todavía un club desplegado ni avatares conectados a dispositivos reales.

La evolución hacia producción requiere revisión de seguridad y privacidad, diseño UX accesible, proveedor de identidad, infraestructura de presencia en tiempo real, motor de moderación, cliente XR, pruebas con participantes adultos y validación legal por jurisdicción.

## 14. Principio rector

**Primero la libertad de encontrarse. Después, la posibilidad de crear juntos.**

La tecnología facilita presencia, expresión y colaboración; no decide por las personas qué vínculos deben formar ni qué experiencias deben convertir en trabajo.
