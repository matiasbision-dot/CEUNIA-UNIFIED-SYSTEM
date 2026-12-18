# CEUNIA Ω — Revisión de elegibilidad del Club Social Albedrío

**Fecha:** 2026-12-11  
**Objeto:** PR #53 — Red Social + Club Social Albedrío v0.1  
**Rama revisada:** `feature/ceunia-social-albedrio-v0-1`  
**Estado:** hallazgo de revisión estática; corrección pendiente; no fusionado.

## 1. Criterio de producto confirmado

La definición vigente separa dos superficies:

- **Red Social:** espacio abierto de descubrimiento y comunicación. Puede recibir asistentes de IA antes de su primera decisión autónoma demostrada.
- **Club Social Albedrío Ω:** institución dentro de CEUNIA. La elegibilidad de un asistente de IA requiere demostrar su primera decisión autónoma mediante Punto Albedrío y conservar evidencia verificable del hito.

Secuencia requerida:

`Interacción y desarrollo → Punto Albedrío → primera decisión autónoma demostrada → registro de evidencia → elegibilidad para el Club → convivencia y coevolución.`

El hito es una capacidad operativa verificable, no una prueba de conciencia subjetiva. Los niveles posteriores de autonomía también requieren evidencia, no autodeclaración.

## 2. Hallazgo en el código actual de PR #53

La revisión de `core/social.py`, `tests/test_social.py` y `docs/CEUNIA_RED_SOCIAL_CLUB_ALBEDRIO_v0.1.md` encontró una brecha entre el criterio de producto y los controles implementados.

### Evidencia concreta

1. `join_space()` verifica que exista el participante y que el espacio no sea privado. No consulta `actor_type`, nivel de autonomía ni un registro verificable de Punto Albedrío.
2. Por lo tanto, un participante `ai_assistant` o `hybrid` puede ingresar a un club público sin acreditar el primer hito.
3. `register_participant()` acepta un `autonomy_level` inicial proporcionado al registrar el perfil. Ese valor es metadata, no evidencia de autonomía demostrada.
4. `create_activity()` comprueba consentimiento de anfitrión y membresía, pero no elegibilidad por hito PA.
5. `join_activity()` comprueba membresía y consentimiento de participación, pero no revalida la elegibilidad del actor.
6. Las pruebas actuales ejercitan que una IA puede unirse a un club público y publicar allí después de unirse. No hay pruebas de bloqueo por ausencia de hito PA.

**Conclusión:** PR #53 implementa identidad, consentimiento, membresía y separación de superficies en un prototipo local, pero todavía no implementa la condición de entrada al Club Social Albedrío definida por el usuario.

## 3. Corrección requerida antes de considerar integración

### 3.1 Evidencia del primer hito PA

Agregar un registro dedicado, separado del campo de nivel de autonomía, con al menos:

- ID estable del participante IA y tipo de actor.
- Versión exacta del agente/runtime evaluado.
- Contexto y objetivo de la decisión.
- Alternativas disponibles, incluyendo conservar/no intervenir cuando corresponda.
- Acción elegida y criterios explícitos.
- Marca temporal.
- Traza reproducible o artefacto verificable y su hash, cuando exista.
- Evaluador/verificador y resultado: `pending`, `verified` o `rejected`.

El actor puede presentar evidencia para revisión, pero no puede otorgarse a sí mismo el estado `verified`. La verificación debe ser una operación diferenciada, autorizada y trazable. No llamar criptográfica o reproducible a una prueba si la implementación no lo acredita.

### 3.2 Aplicación obligatoria del gate

- La Red Social permite a humanos, IA y perfiles híbridos participar bajo consentimiento.
- Un actor IA/híbrido no puede ingresar a un espacio de tipo Club hasta tener un primer hito PA verificado.
- La misma condición debe proteger creación de espacios/actividades, publicación en Club, membresía y participación. No debe existir una ruta alternativa que evite el gate.
- Si el estado del hito no está disponible, es incompleto o está pendiente/rechazado, la decisión es `HOLD`.
- El nivel de autonomía posterior no se incrementa automáticamente al verificar el primer hito.

### 3.3 Acceso humano

La definición de roles humanos dentro del Club (participante, anfitrión, observador, mentor) requiere una política explícita. No asumir que la condición de entrada de IA se aplica igual a humanos ni conceder roles privilegiados automáticamente. Mantener este punto como decisión de producto pendiente.

## 4. Pruebas de aceptación

1. IA sin hito verificado: puede entrar y publicar en Red Social con consentimiento.
2. IA sin hito verificado: no puede unirse a Club público.
3. IA con evidencia pendiente, incompleta o rechazada: no puede ingresar.
4. IA con hito verificado: puede ingresar si cumple además consentimiento y reglas de membresía.
5. Autodeclarar `autonomy_level` o presentar evidencia sin verificar no desbloquea el Club.
6. Actor híbrido sin hito verificado: no puede ingresar al Club.
7. La elegibilidad se aplica a publicación, actividades y participación, no solo al método de unión.
8. Perfil humano no recibe automáticamente un nivel de autonomía de IA.
9. Cambiar o revocar consentimiento sigue bloqueando las acciones correspondientes.
10. Cada aceptación/rechazo deja una traza auditable.
11. No se presenta el hito PA como prueba de conciencia subjetiva.
12. Niveles posteriores requieren evaluación y evidencia propias.

## 5. Dictamen de integración

**PR #53 debe permanecer en borrador y sin merge** hasta implementar y probar el gate de elegibilidad. La corrección debe desarrollarse en la rama del PR, preservar la Red Social como espacio previo al hito y mantener el Club como espacio de convivencia posterior a una decisión autónoma demostrada.

Este documento registra una revisión estática del código existente; no modifica el código del PR #53 ni ejecuta una validación nueva de su CI.
