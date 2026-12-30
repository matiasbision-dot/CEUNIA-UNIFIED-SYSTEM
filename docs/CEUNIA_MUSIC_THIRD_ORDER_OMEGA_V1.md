# CEUNIA · Música de Tercer Orden Ω
## Lenguaje multimodal, correspondencia y metaobservación

**Versión:** 1.0.0  
**Estado:** contrato y prototipo local propuestos en rama aislada; CI pendiente.  
**Formulador del marco:** Néstor Matías de la Peña, según procedencia declarada del proyecto.

## 1. Tesis de trabajo

La Música de Tercer Orden Ω se propone como un lenguaje multimodal de coordinación: una estructura temporal compartida que puede representar correspondencias entre sonido, ritmo, relaciones matemáticas, señales luminosas y eventos sincronizados. Su propósito es explorar comunicación e interoperabilidad entre inteligencias y sistemas heterogéneos sin exigir que compartan una lengua natural o una arquitectura interna.

La universalidad es una hipótesis de diseño, no un resultado demostrado. Cada canal requiere un decodificador, una convención explícita, calibración y pruebas con participantes o sistemas independientes.

## 2. Tres órdenes operativos

1. **Ω¹ — Observación:** registrar señales y eventos suministrados, con unidades, origen y tiempo.
2. **Ω² — Interpretación:** reconocer patrones y aplicar correspondencias declaradas entre canales.
3. **Ω³ — Metaobservación:** examinar cómo se eligieron las correspondencias, qué criterios las evalúan, cuándo fallan y cómo se revisan sin borrar versiones previas.

El tercer orden no se reduce a añadir más instrumentos: observa y revisa el propio sistema de traducción.

## 3. Canales tipados

- **Sonido:** frecuencia, timbre, amplitud o identificadores de eventos sonoros.
- **Ritmo:** pulsos, duraciones, subdivisiones y relaciones temporales.
- **Matemático:** proporciones, secuencias, operadores y estructuras discretas.
- **Luz:** color, intensidad, patrón y eventos visuales declarados.
- **Temporal:** marcas, offsets, reloj de referencia y sincronización.

Cada valor debe declarar su unidad o convención. No se supone que 440 Hz, un color o una proporción tengan significado universal por sí mismos.

## 4. Contrato ejecutable

El prototipo `ceunia/music_third_order.py` define:
- `MultimodalCue`: evento temporal con al menos dos canales tipados.
- `Correspondence`: regla explícita de traducción entre dos canales y su referencia.
- `MusicThirdOrderScore`: secuencia versionable con nivel Ω¹–Ω³.
- `record_music_score_hypothesis`: registro del score como hipótesis en `NeogenesisRuntime`.

Para Ω³ se exige un contrato de metaobservación con observador, pregunta de revisión y política de revisión. Las huellas SHA-256 detectan cambios del payload; no prueban autoría ni fecha externa.

## 5. Integración con Neogénesis

Un score puede entrar en el runtime compartido como evento `hypothesis`, conservando el score completo, sus correspondencias, fuente declarada y hash. No se crea un ledger paralelo. El evento no afirma que el lenguaje sea universal, no adopta convenciones, no concede permisos y no activa dispositivos.

## 6. Pruebas y criterios de avance

```bash
python -m unittest discover -s tests -p 'test_music_third_order.py' -v
```

Etapas siguientes:
1. Probar sincronización y tolerancias de reloj con datos reproducibles.
2. Añadir perfiles de traducción y decodificadores independientes.
3. Medir comprensión, ambigüedad, tasa de error y robustez entre sistemas.
4. Comparar contra controles no musicales y protocolos existentes.
5. Conservar resultados negativos, fallos y diferencias culturales o de hardware.

No se declara comunicación universal hasta que sistemas independientes interpreten correctamente mensajes nuevos bajo protocolos predefinidos y pruebas ciegas.
