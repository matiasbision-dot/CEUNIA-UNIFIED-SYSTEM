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

Corte de inspección y actualización: 2026-12-30. Repositorio consultado: `matiasbision-dot/CEUNIA-UNIFIED-SYSTEM`.

| Artefacto / referencia | Estado documentado | Alcance y límite |
|---|---|---|
| PR #335 | Merged a main, 2026-12-26 | Primera capa del motor relacional Ω³; 9/9 workflows reportados en el HEAD exacto. |
| PR #339 | Merged a main, 2026-12-26 | Persistencia/replay sobre ledger Ω12; la fusión está registrada directamente en GitHub. Los resultados de CI deben asociarse al HEAD exacto consultado. |
| PR #336 | Merged a main, 2026-12-27 | Protocolos LIBÉLULA Ω11/Ω12 y Punto Albedrío en alcance de investigación; no equivale a autorización de ejecución. |
| PR #50 | Merged a main, 2026-12-27 | Experimento de Neogénesis continua con Punto Albedrío; conservar su alcance experimental. |
| PR #340 | Referencia pendiente de reconfirmación | No utilizar como hito de integración hasta verificar metadatos, diff y commit de fusión. |
| Issue #337 | Abierto al último registro consultado | Conserva alcance P0 restante: consentimiento verificable/revocación, solapamiento parcial, puentes tipados, concurrencia, seguridad y pruebas adicionales. |
| `ceunia/neogenesis_runtime.py` | Código localizado en main | Runtime experimental append-only con cadena hash y checkpoints PA; revisar código y tests del commit para el estado exacto. |
| `ceunia/neogenesis_engine.py` | Código localizado en main | Motor de candidatos relacionales; no representa por sí solo toda la teoría. |
| `ceunia/neogenesis_persistence.py` | Código localizado en main | Adaptador de persistencia sobre Memoria Viva/ledger compartido; no crea una base paralela. |

Los detalles anteriores se deben reconfirmar contra el commit exacto antes de usarlos en una presentación externa. Los estados técnicos no acreditan por sí mismos eficacia real, conciencia subjetiva ni validación científica.

## Consolidación integradora Ω³ — corte 2026-12-30

| Propuesta | Estado observado | Alcance |
|---|---|---|
| PR #342 | Draft abierto | White Paper, Documento Maestro y AIIU; contenido incorporado en la propuesta integradora #346. |
| PR #343 | Draft abierto | Catálogo universal, contratos de capacidades, admisión evolutiva y semántica de intención; contenido incorporado en #346. |
| PR #345 | Draft abierto | Adaptador Neogénesis → Metaobservación y autoobservación recursiva; contenido incorporado en #346. |
| PR #346 | Draft abierto contra main | Consolidación de los tres alcances anteriores en 30 archivos. HEAD auditado `658b5677b30e0eaf3afd4530a73fc4b05d69ddff`; 16/16 workflow runs completados con éxito en ese SHA. No fusionado ni desplegado. |

La integración #346 supera los checks automatizados consultados, pero todavía requiere revisión funcional del diff, coherencia de procedencia, revisión de seguridad y decisión de fusión. Los checks no acreditan conexiones externas de proveedores ni operación productiva. La rama `main` se mantuvo en `640a5f5451d1ff10d6bc6139b7fe9f8f07dbdf8e` durante esta auditoría.



## Estado de la propuesta integradora #347 — corte 2026-12-30

- PR #347 integra el catálogo, Neogénesis, Metaobservación Ω³, AIIU, MISI-Ω/ONECLICK y ZEUNIA sensorial en una propuesta única contra `main`.
- HEAD auditado antes de reforzar la verificación AIIU: `687daaa1c92cbd3667dfff8b107af674b79a1d20`.
- Base `main`: `640a5f5451d1ff10d6bc6139b7fe9f8f07dbdf8e`.
- CI del HEAD anterior: 19 workflows completados exitosamente; 21 check-runs exitosos y un check de despliegue omitido. No se desplegó. La verificación AIIU reforzada se incorporó después y requiere CI propio.
- La revisión de AIIU identificó que la rama integradora debía incorporar también la verificación reforzada de procedencia y relaciones del commit `025e36a0ea03475a4d56c3962cd5821e249d91cb` de #346. Esa mejora se trasladó a #347 en el commit `8a135789e42246d1ba524169be0063aa9dd3fe3d`; el CI de ese HEAD debe completarse antes de declarar validada la revisión.
- La propuesta continúa sin fusionar. La validación automatizada no equivale a revisión humana, validación externa, operación física ni despliegue productivo.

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
- Pull request de origen: [#342 — Neogénesis Evolutiva: white paper v0.1 y trazabilidad de autoría](https://github.com/matiasbision-dot/CEUNIA-UNIFIED-SYSTEM/pull/342) (Draft independiente; su contenido fue incorporado a la propuesta integradora #346, todavía sin fusionar a main).
- Commit de creación del white paper: `75795548fecc9bda824e9f8234d40cf3593af657`.
- Blob SHA del white paper: `dd2370baf3d85ab14baecf4f7b9548d47195b7df`.
- Commit de creación del registro de procedencia: `a95e70fe979df8f024e93ba4da1f4c68620b7aa9`.
- Blob SHA del registro de procedencia: `04611f011b1bf9bd4299d438bca0fb6c118f6dad`.
- HEAD de la rama al abrir el PR: `44cd0f134eb66ad3121fbd5b62f8c760ed66d8c8`.
- Los commits de actualización del índice y README forman parte de la misma rama y del mismo PR.
- CI de la propuesta integradora: 16/16 workflow runs exitosos en el HEAD auditado de #346 (`658b5677b30e0eaf3afd4530a73fc4b05d69ddff`). Este resultado no debe atribuirse retroactivamente al HEAD histórico de #342.
