# CEUNIA Ω | PCIAE v0.1
## PA-SELF-001 — Autoobservación y correspondencia entre intención, acción y evidencia

**Estado:** especificación inicial en rama de trabajo. No es todavía un módulo ejecutable ni una validación técnica.
**Issue:** https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/issues/96

## 1. Propósito

El Metaobservador debe auditar también las afirmaciones del propio CEUNIA. El sistema no puede contabilizar una intención como acción, ni una acción como resultado exitoso sin evidencia suficiente.

## 2. Unidad de auditoría: afirmación de progreso

Cada afirmación se clasifica en una categoría principal:

| Categoría | Significado | Evidencia mínima |
|---|---|---|
| INTENCIÓN | Objetivo, plan o decisión aún no ejecutada | Solicitud o decisión registrada |
| ACCIÓN | Operación efectivamente realizada | Actor, fecha y referencia de operación |
| RESULTADO | Efecto observado tras una acción | Observación y método de medición |
| EVIDENCIA | Artefacto que respalda una afirmación | URI/identificador, tipo, versión o hash cuando corresponda |

El estado de verificación se registra por separado:

- `UNVERIFIED`: evidencia ausente o no examinada.
- `INTERNALLY_VERIFIED`: comprobación interna reproducible.
- `REPRODUCED`: tercero o entorno independiente reprodujo el procedimiento.
- `EXTERNALLY_VALIDATED`: evaluación externa documentada.

No se debe inferir un nivel superior a partir del inferior.

## 3. Reglas invariantes

1. INTENCIÓN nunca equivale automáticamente a ACCIÓN.
2. ACCIÓN no implica éxito ni demuestra por sí sola un RESULTADO.
3. RESULTADO debe enlazar la acción de origen y el método de observación.
4. Evidencia ausente, rota, inaccesible o contradictoria se informa como brecha.
5. Declaración del autor, inferencia del modelo y observación independiente deben conservar procedencias distintas.
6. Los resultados negativos no se eliminan: se conservan para aprendizaje con contexto y limitaciones.
7. Un hash respalda integridad de bytes, no la verdad del contenido.
8. Punto Albedrío evalúa y recomienda; no concede permisos ni ejecuta por sí solo.
9. Las afirmaciones sobre CEUNIA están sujetas al mismo estándar que las afirmaciones sobre sistemas externos.

## 4. Registro mínimo propuesto

```json
{
  "schema_version": "pciae/0.1",
  "claim_id": "string",
  "cycle_id": "string",
  "claim_type": "INTENTION | ACTION | RESULT",
  "statement": "string",
  "actor": "human | system | external",
  "timestamp": "ISO-8601",
  "system_version": "string",
  "action_reference": null,
  "evidence": [],
  "verification_status": "UNVERIFIED | INTERNALLY_VERIFIED | REPRODUCED | EXTERNALLY_VALIDATED",
  "observed_result": null,
  "limitations": []
}
```

Cada evidencia debe incluir, como mínimo, tipo, referencia estable, procedencia y descripción. No incluir secretos ni datos personales innecesarios.

## 5. Flujo de autoauditoría

1. Capturar la afirmación sin elevar su categoría.
2. Resolver referencias a acciones y artefactos.
3. Comprobar disponibilidad, integridad y correspondencia de la evidencia.
4. Comparar el estado declarado con el estado observado.
5. Emitir discrepancias y límites.
6. Enviar la discrepancia a Punto Albedrío para evaluación.
7. Conservar el registro y su historial de correcciones.

## 6. Primer caso PA-SELF-001

Afirmación: “Punto Albedrío activado; CEUNIA sobre CEUNIA activado”.

Clasificación:
- Tipo: INTENTION / declaración de activación conceptual.
- Estado: UNVERIFIED como implementación técnica.
- Evidencia disponible: registro conversacional de la declaración y creación de la issue #96.
- Evidencia todavía ausente: módulo ejecutable, pruebas automatizadas, workflow CI y demostración reproducible.
- Conclusión: activación conceptual registrada; autoobservación técnica aún no implementada.

La creación de esta especificación y de la issue es una acción documental verificable, no prueba de que el mecanismo esté operativo.

## 7. Criterios para pasar a implementación

- Esquema JSON validado y versionado.
- Validador que rechace categorías y estados desconocidos.
- Pruebas para evidencia ausente, rota, contradictoria y válida.
- Regla explícita que impida promover INTENTION a ACTION o RESULT.
- Reporte de auditoría con afirmación, evidencia, discrepancia y estado.
- Ejemplos reproducibles: positivo, negativo y pendiente.
- CI verde en PR.
- Revisión humana antes de integrar.

## 8. Límites

PCIAE verifica clasificación, trazabilidad y correspondencia entre afirmaciones y artefactos disponibles. No demuestra verdad absoluta, intención subjetiva, conciencia ni causalidad. Una evidencia técnicamente válida puede ser insuficiente para respaldar la interpretación que se le atribuye.

---
**CEUNIA Ω | PA-SELF-001 | PCIAE v0.1**
