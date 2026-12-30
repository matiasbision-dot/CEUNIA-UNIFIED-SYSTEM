# CEUNIA NEOLEX Ω ↔ Neogénesis Ω³ — puente de vocabulario vivo

**Versión:** 1.0.0  
**Estado:** implementación local propuesta en rama aislada; pendiente de CI y revisión.  
**Alcance:** registrar candidatos NEOLEX como hipótesis en el runtime Neogenético compartido.

## Propósito

El puente conecta el descubrimiento léxico de `ceunia/neolex.py` con `NeogenesisRuntime`. Un vocablo o definición candidata puede entrar en la misma cadena de eventos que otras hipótesis neogenéticas, manteniendo su identidad, su hash de registro, su estado epistemológico y sus referencias.

No crea un segundo ledger ni modifica el catálogo aprobado.

## Flujo

1. NEOLEX produce un `LexicalCandidate` con identidad estable y `record_sha256`.
2. El puente serializa el registro completo y conserva la fuente y la autoría declaradas, si fueron suministradas.
3. El candidato se incorpora como evento `hypothesis`, con evidencia `unknown`.
4. El evento queda encadenado al `NeogenesisRuntime` compartido y puede persistirse mediante el event sink ya existente.
5. La repetición del mismo registro es idempotente. Una revisión con hash diferente produce un evento distinto.
6. La adopción sigue siendo una decisión separada, revisable y autorizada por los mecanismos existentes.

## Contrato

API: `record_lexical_candidate(runtime, candidate, ...)`.

Campos conservados:
- registro NEOLEX completo, incluyendo `candidate_id`, `record_sha256`, término, definición, formación, contexto, relaciones, posibilidades y estado;
- referencia de fuente y autoría declarada, cuando existan;
- estado de adopción `not_adopted`;
- autorización `not_granted` y ejecución `not_executed`;
- referencia SHA-256 del registro NEOLEX.

## Invariantes

- No se infiere autoría: `declared_author` solo conserva una declaración explícita.
- No se confunde ausencia en el lexicón local con novedad histórica.
- El candidato entra como hipótesis, nunca como hecho verificado.
- No se actualiza ni promueve el catálogo de vocablos.
- No se conceden permisos ni se ejecutan acciones.
- El event sink compartido conserva la regla de persistir antes de mutar el runtime.
- No se crea una segunda memoria o cadena de eventos.

## Pruebas

```bash
python -m unittest discover -s tests -p 'test_neolex_neogenesis_bridge.py' -v
python -m unittest discover -s tests -p 'test_neolex.py' -v
python -m unittest discover -s tests -p 'test_neogenesis_meta_observer.py' -v
```

La integración no se considera validada hasta que estas pruebas y la suite de CI se ejecuten sobre el HEAD exacto de la rama.

## Madurez y límites

Esta etapa implementa el puente de registro. No implementa todavía análisis semántico profundo, búsqueda de corpus externos, reconocimiento fonético, generación de IPA, sincronización entre proveedores ni adopción automática. Esas capacidades requieren contratos, fuentes y pruebas propios.
