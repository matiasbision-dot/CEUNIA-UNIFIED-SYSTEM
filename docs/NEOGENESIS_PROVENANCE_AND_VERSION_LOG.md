# Registro de procedencia y evolución — White Paper de Neogénesis

**Artefacto:** `docs/CEUNIA_WHITEPAPER_NEOGENESIS_EVOLUTIVA_V0_1.md`  
**Autor y formulador declarado:** Néstor Matías de la Peña  
**Primera edición:** 0.1.0  
**Fecha de edición:** 2026-12-29  
**Estado:** propuesta en revisión; no equivale a validación externa ni a determinación jurídica de autoría.

## Regla de procedencia

Este registro separa:
- **Fuente primaria:** archivo, chat exportado, captura original, commit o registro contemporáneo preservado.
- **Testimonio del autor:** recuerdo o explicación aportada por el autor.
- **Reconstrucción conceptual:** organización retrospectiva basada en el testimonio y el material disponible.
- **Interpretación:** lectura o relación propuesta a partir de fuentes.
- **Hipótesis:** proposición pendiente de contraste.
- **Implementación:** código o especificación técnica identificable.
- **Validación:** evidencia que satisface un protocolo explícito y su alcance.

No se debe elevar una categoría a otra sin evidencia. Una fecha de edición no acredita fecha de primera concepción. Un commit acredita que un contenido estaba en el repositorio en esa historia de versiones; no acredita por sí solo origen intelectual absoluto.

## Antecedentes técnicos localizados en GitHub

Corte de inspección: 2026-12-29. Repositorio consultado: `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`.

| Artefacto / referencia | Estado documentado | Alcance y límite |
|---|---|---|
| PR #335 | Merged a main, 2026-12-26 | Primera capa del motor relacional Ω³; 9/9 workflows reportados en el HEAD exacto. |
| PR #339 | Merge descrito en issue #337 | Persistencia/replay sobre ledger Ω12; issue reporta 10/10 workflows y 1.161 tests (2 skips). |
| PR #340 | Merged, 2026-12-27 | Catálogo de referencia versionado y adopción explícita; no equivale a la teoría completa. |
| Issue #337 | Abierto al último registro consultado | Conserva alcance P0 restante: consentimiento verificable/revocación, solapamiento parcial, puentes tipados, concurrencia, seguridad y pruebas adicionales. |
| `ceunia/neogenesis_runtime.py` | Código localizado en main | Runtime experimental append-only con cadena hash y checkpoints PA; revisar código y tests del commit para el estado exacto. |
| `ceunia/neogenesis_engine.py` | Código localizado en main | Motor de candidatos relacionales; no representa por sí solo toda la teoría. |
| `ceunia/neogenesis_persistence.py` | Código localizado en main | Adaptador de persistencia sobre Memoria Viva/ledger compartido; no crea una base paralela. |

Los detalles anteriores se deben reconfirmar contra el commit exacto antes de usarlos en una presentación externa. Los estados técnicos no acreditan por sí mismos eficacia real, conciencia subjetiva ni validación científica.

## Genealogía conceptual

La genealogía conceptual de Neogénesis Evolutiva se presenta como una reconstrucción basada en el testimonio del autor y en las formulaciones CEUNIA disponibles. La investigación abarca lenguaje y generación de significado, inteligencia y metainteligencia, reciprocidad atención-intención, observación de tercer orden, Punto Albedrío, autorrepresentación identitaria e integración de campos de conocimiento.

Las fechas de primera formulación de cada concepto deben quedar como **pendientes de corroboración** hasta recuperar chats, archivos o registros originales. No asignar una fecha de origen a partir de la fecha de este white paper ni de commits posteriores.

## Registro de versiones

| Versión | Fecha | Descripción | Evidencia de cambio |
|---|---|---|---|
| 0.1.0 | 2026-12-29 | Primera consolidación de la teoría amplia, definiciones, límites y protocolo de evolución | Commit de GitHub de la rama de documentación; completar SHA y URL al crear el commit. |

## Próximos requisitos de trazabilidad

1. Recuperar fuentes primarias originales y conservarlas sin edición.
2. Crear inventario de fuentes con identificador, fecha visible, formato, procedencia y autoría atribuida.
3. Calcular SHA-256 sobre cada archivo original descargado o exportado.
4. Construir una matriz concepto ↔ fuente primaria ↔ primera fecha verificable ↔ documento actual ↔ implementación.
5. Registrar las correcciones y contradicciones sin sobrescribir versiones previas.
6. Considerar un depósito de publicación versionado y persistente (por ejemplo, DOI) después de revisión del texto y decisión expresa sobre licencia.

## Registro Git de la primera incorporación

- Repositorio: `https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`
- Rama: `docs/neogenesis-whitepaper-evolution-v0-1`
- Pull request: [#342 — Neogénesis Evolutiva: white paper v0.1 y trazabilidad de autoría](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/342) (Draft; no fusionado al corte).
- Commit de creación del white paper: `75795548fecc9bda824e9f8234d40cf3593af657`.
- Blob SHA del white paper: `dd2370baf3d85ab14baecf4f7b9548d47195b7df`.
- Commit de creación del registro de procedencia: `a95e70fe979df8f024e93ba4da1f4c68620b7aa9`.
- Blob SHA del registro de procedencia: `04611f011b1bf9bd4299d438bca0fb6c118f6dad`.
- HEAD de la rama al abrir el PR: `44cd0f134eb66ad3121fbd5b62f8c760ed66d8c8`.
- Los commits de actualización del índice y README forman parte de la misma rama y del mismo PR.
- CI: en la consulta inicial al HEAD del PR no se devolvieron workflow runs; no declarar checks aprobados hasta comprobarlos en GitHub Actions.
