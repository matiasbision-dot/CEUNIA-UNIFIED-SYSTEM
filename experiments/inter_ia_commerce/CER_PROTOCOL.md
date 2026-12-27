# CER · Protocolo de Evidencia y Trazabilidad 1.0

## 1. Propósito

Conservar evidencia reproducible de cada ejecución experimental de CEUNIA INTER-IA Ω sin confundir integridad criptográfica con veracidad de los datos.

## 2. Identidad del experimento

Cada corrida debe registrar:
- protocol_id: `CEUNIA-INTERIA-COMMERCE-CSV-1.0`
- run_id único no derivado de datos personales.
- fecha/hora UTC.
- commit SHA y branch.
- versión de Python y dependencias.
- hash SHA-256 del CSV exacto.
- hash SHA-256 de escenarios y política.
- identificadores y versiones de agentes/adaptadores.
- parámetros de frescura y reglas de decisión.

## 3. Registro por operación

Campos mínimos:
- operation_id seudónimo.
- scenario_id.
- source_id y source_hash.
- entradas minimizadas; no guardar PII en fixtures.
- resultado de cada agente.
- hallazgos del Metaobservador.
- decisión Punto Albedrío y razones.
- autorización requerida / recibida.
- external_action_executed (debe ser false en 1.0).
- resultado esperado y observado.
- duración y costo, si se miden.
- event_hash y previous_hash.

## 4. Estados de evidencia

- HYPOTHESIS: afirmación a probar.
- REPORTED: resultado comunicado pero no reproducido.
- REPRODUCED_PENDING_AUDIT: repetido con artefactos disponibles, pendiente revisión independiente.
- INDEPENDENTLY_VALIDATED: reproducido por revisor independiente con datos y método inspeccionables.
- NEGATIVE: resultado desfavorable conservado con sus condiciones.

No elevar el estado por la mera existencia de un hash o un test unitario.

## 5. Integridad y custodia

- Hash SHA-256 del archivo fuente sin normalizar.
- Hash de cada evento con encadenamiento al evento anterior.
- Artefactos JSON de resultados.
- No sobrescribir resultados anteriores; generar nuevo run_id.
- Conservar errores y ejecuciones negativas.
- Acceso limitado y política de retención acordada con la empresa.
- No publicar CSV empresarial ni datos personales en repositorios públicos.

## 6. Reproducibilidad

Un tercero autorizado debe poder:
1. recuperar el commit exacto;
2. obtener el dataset de prueba autorizado;
3. verificar sus hashes;
4. ejecutar el comando documentado;
5. comparar resultados con el artefacto original;
6. verificar la cadena de eventos;
7. documentar diferencias de entorno.

## 7. Límites

Un hash prueba que un contenido coincide con el contenido hasheado. No prueba quién creó el archivo, si el dato era correcto, si la fuente era legítima ni si el proceso empresarial ocurrió realmente. Para elevar autenticidad se requiere custodia de origen, identidad verificable, permisos y, cuando corresponda, firma digital.
