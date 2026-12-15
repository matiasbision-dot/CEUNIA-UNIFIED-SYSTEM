# CEUNIA Ω11 — Esquema mínimo de datos y separación de identidad

**Versión:** 0.1  
**Estado:** PROPUESTA TÉCNICA PARA REVISIÓN. No autoriza reclutamiento, consentimiento, recolección ni ejecución del piloto.  
**Esquema machine-readable:** `schemas/omega11_evaluation_record.schema.json`

## 1. Principio

Diseñar el dataset analítico para que no necesite nombres, correos, teléfonos, direcciones, documentos, voz, imagen, ubicación precisa, datos sensibles ni texto libre sobre participantes o evaluadores.

Los identificadores del esquema son seudónimos aleatorios, no anonimización garantizada. Si existe una tabla que permite vincularlos con personas, los datos siguen siendo potencialmente identificables y deben tratarse como datos personales conforme a la revisión legal aplicable.

## 2. Separación en dominios

Mantener, si una revisión competente autoriza el estudio, cuatro repositorios lógicamente separados:

1. **Registro de consentimiento:** evidencia de consentimiento y retiro, custodiada por el responsable autorizado. Nunca se incorpora al dataset de puntuaciones.
2. **Bóveda de correspondencias:** relación entre identidad y código de participante, si resulta estrictamente necesaria. Cifrada, acceso mínimo, clave separada y nunca versionada en Git.
3. **Asignación y sesiones:** código seudónimo de participante, sesión, condición, orden y métricas técnicas mínimas. Acceso restringido; no se entrega a evaluadores.
4. **Evaluaciones ciegas:** registros definidos por el JSON Schema. Solo contienen ID de salida ciega, ID seudónimo del evaluador, versión de rúbrica, fecha UTC sin hora precisa, puntuaciones, códigos de motivo y referencias opacas a fragmentos.

No almacenar la tabla de correspondencia, formularios de consentimiento, claves, datos brutos de identidad ni material de reclutamiento en este repositorio.

## 3. Campos admitidos en la evaluación ciega

| Campo | Uso |
|---|---|
| record_id | Identificador aleatorio de registro |
| study_id | Código técnico del estudio |
| rubric_version | Versión congelada de la rúbrica |
| blinded_output_id | ID aleatorio de la entrega, sin condición visible |
| evaluator_id | Código seudónimo del evaluador |
| evaluation_day_utc | Día UTC, sin hora/minuto |
| scores D1–D5 | Entero 1–5 o null |
| no_evaluable_reasons | Código cerrado si una dimensión es null |
| evidence_refs | Referencias opacas a fragmentos, nunca texto copiado |
| evaluator_inferred_condition | yes / no / unsure |
| deviation_code | Código cerrado de desviación |

El JSON Schema prohíbe propiedades adicionales. No incluye nombre, email, IP, user-agent, ubicación, voz, imagen, edad, género, profesión, afiliación, condición experimental ni campo libre de comentarios.

## 4. Reglas para faltantes y evidencia

- `null` representa NO EVALUABLE o ausencia de puntuación; el motivo se registra mediante código cerrado.
- No convertir faltantes en una puntuación 3 ni imputarlos silenciosamente.
- `evidence_refs` contiene solo IDs opacos; la fuente se mantiene en repositorio autorizado y separado.
- No pegar citas largas, textos fuente ni justificaciones libres. Si una justificación narrativa fuese imprescindible, debe diseñarse un campo separado con revisión de privacidad y procedimiento de redacción antes de autorizarlo.
- La condición experimental se mantiene fuera del archivo de evaluación ciega hasta cerrar y congelar las puntuaciones independientes.

## 5. Minimización y seguridad

- Generar códigos aleatorios sin significado semántico; no usar iniciales, fechas de nacimiento ni números de documento.
- No incluir claves de correspondencia en código, issues, commits, artefactos CI ni logs.
- No usar datos reales en las pruebas automatizadas. Los artefactos de CI deben seguir siendo sintéticos.
- Cifrado en tránsito y reposo, control de acceso por rol, registro de accesos y copias de seguridad protegidas deben definirse en el plan operativo aprobado.
- Definir plazo de conservación, responsable de eliminación, mecanismo de retiro y tratamiento de copias antes de cualquier recolección. Todos esos plazos y responsables permanecen PENDIENTES.
- No publicar filas individuales, incluso seudonimizadas. Publicar solo agregados revisados contra riesgo de reidentificación.

## 6. Límites de la propuesta

Este esquema reduce la exposición de datos en el dataset de evaluación, pero no garantiza anonimato ni cumplimiento legal. La evaluación de impacto, base jurídica, consentimiento, retención, acceso y eventual aprobación ética deben determinarse para la jurisdicción e institución reales. La tarea candidata, la población, el tamaño de muestra, los responsables y las autorizaciones continúan PENDIENTES.

**Estado operativo: NO INICIAR.** El esquema es documentación de diseño, no una autorización para recolectar datos.
