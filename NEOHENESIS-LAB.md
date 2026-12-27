# NEOHÉNESIS LAB Ω v0.1

Primer prototipo local de convergencia humano-IA dentro de CEUNIA Ω.

## Estado de evidencia

**Implementado en esta versión**
- Captura de texto.
- Representación heurística explícita.
- Generación de cuatro tipos de posibilidades.
- Simulación estructural de reversibilidad y evidencia requerida.
- Puerta Punto Albedrío con autorización humana explícita.
- Registro JSONL opcional con cadena SHA-256 verificable; no persiste el texto original, solo hash y metadatos heurísticos.
- Pruebas unitarias.

**Todavía no implementado**
- Entrada/salida por voz o imagen.
- Conexión con modelos externos.
- Memoria semántica entre sesiones.
- Aprendizaje automático o actualización autónoma.
- Realidad mixta.
- Ejecución de acciones externas.

La generación actual utiliza reglas y plantillas. No constituye una medición de conciencia, comprensión subjetiva ni calidad semántica validada.

## Ejecutar

Desde la raíz del repositorio, con Python 3.11 o compatible:

```bash
python -m unittest tests.test_neohenesislab -v
python -m examples.neohenesislab_demo
```

No requiere paquetes de terceros.

## Ciclo

CAPTURE → REPRESENT → GENERATE → SIMULATE → PUNTO ALBEDRÍO → TRACE.

Una opción seleccionada no produce ejecución externa. El parámetro human_authorized es una afirmación del llamador para pruebas, no identidad autenticada, consentimiento verificable ni permiso. Punto Albedrío nunca marca execution_authorized=true en este prototipo.

## Trazabilidad

Cada ciclo puede guardarse en JSONL. El texto original no se persiste: se conserva SHA-256, cantidad de caracteres/palabras y marcadores heurísticos. La cadena puede verificarse desde una instancia nueva después de reiniciar. SHA-256 permite detectar modificaciones en la secuencia registrada; no constituye por sí solo una firma digital, sello de tiempo externo, backup seguro ni prueba legal de autoría.

## Próximas validaciones

1. Pruebas de regresión con experiencias variadas.
2. Evaluación humana de fidelidad de representación y utilidad de alternativas.
3. Pruebas de entradas ambiguas, adversariales y vacías.
4. Comparación de versiones sin sobrescribir registros originales.
5. Integración con Memoria Viva y Metaobservador existentes, después de revisar sus contratos.
