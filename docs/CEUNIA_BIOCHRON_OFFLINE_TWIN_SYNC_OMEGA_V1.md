# CEUNIA BIOCHRON Ω + OFFLINE TWIN SYNC v1.0

**Estado:** implementación local experimental + contrato de datos + pruebas unitarias. No es integración biométrica ni gemelo clínico.
**Relación:** extiende BIOCHRON Ω, Living Graph Ω, Memoria Viva y el ciclo temporal; no crea un proyecto paralelo.

## Investigación y síntesis

ISO/IEC 30173:2023 define el gemelo digital como una representación digital conectada a la entidad objetivo para permitir convergencia entre estados físicos y digitales a una tasa de sincronización apropiada. Una réplica visual sin conexión de datos no basta para ser un gemelo sincronizado.

El cabello del cuero cabelludo crece en ciclos asincrónicos y con variación individual y regional. Una media aproximada de 1 cm/mes sirve como prior de simulación, no como medición individual. Un estudio de uñas informó medias de 3,47 mm/mes para uñas de manos y 1,62 mm/mes para uñas de pies en una muestra pequeña de adultos jóvenes. No deben extrapolarse como constantes personales.

## Modelo temporal

1. **Cronológico:** UTC con zona explícita; tiempo monotónico solo dentro de una sesión.
2. **Orgánico:** mediciones observadas y estimaciones individuales calibradas.
3. **Informacional:** secuencia de eventos y versiones.
4. **Evolutivo:** diferencias entre estados, proyecciones y observaciones.

El avatar puede evolucionar offline desde el último estado conocido. No puede afirmar que observó cambios biológicos que no fueron medidos. Toda variable debe marcarse measured, estimated, simulated o unknown.

## Implementación

Módulo: ceunia/integration/biochron_twin.py

- Ledger local con eventos inmutables y hashes SHA-256 de integridad.
- Apéndice idempotente de eventos.
- Proyección de cabello y uñas basada en tasas configurables, etiquetada siempre como simulación.
- Reconciliación offline mediante unión de eventos, deduplicación e identificación de colisiones.
- No aplica last-write-wins silencioso cuando dos snapshots concurrentes divergen.
- Recuperación del snapshot más reciente y señalización de revisión humana ante divergencia simultánea.
- Sin sensores, telemetría, almacenamiento remoto, autenticación ni sincronización de red.

## Uso mínimo

    from ceunia.integration.biochron_twin import (
        create_twin, make_event, append_event, estimate_keratin_growth
    )
    ledger = create_twin("twin-demo",
        created_at_utc="2026-12-20T00:00:00Z", actor_id="device-local")
    event = make_event(twin_id="twin-demo", actor_id="device-local",
        sequence=1, observed_at_utc="2026-12-20T01:00:00Z",
        event_type="twin.snapshot", payload={"avatar_version": 1},
        evidence_type="measured")
    ledger = append_event(ledger, event)
    projection = estimate_keratin_growth(
        baseline_at_utc="2026-12-01T00:00:00Z",
        observed_at_utc="2027-01-01T00:00:00Z")
    assert projection["evidence_type"] == "simulated"

## Gobernanza y límites

- Datos personales y biométricos: consentimiento granular, minimización, cifrado y retención definida antes de producción.
- SHA-256 acredita integridad del contenido comparado, no autoría ni fecha confiable.
- Los timestamps del dispositivo pueden estar equivocados; una futura autoridad de tiempo debe registrar fuente, incertidumbre y resincronización.
- El módulo no determina salud, edad biológica, estrés, nutrición ni fase circadiana.
- Las tasas poblacionales son valores de partida para visualización, no predicción fisiológica individual.
- La reconciliación conserva eventos divergentes; la resolución semántica requiere reglas de dominio o revisión humana.
- No se ejecutan acciones externas ni se concede autonomía al avatar.

## Validación

Pruebas incluidas: proyección etiquetada como simulada; inmutabilidad e idempotencia; unión de eventos offline; detección de snapshots concurrentes divergentes; deduplicación; rechazo de intervalos temporales inválidos.

## Próximas puertas

1. Ejecutar CI y revisar tests en GitHub.
2. Integrar con Memoria Viva mediante adaptador explícito, sin acoplamiento prematuro.
3. Añadir almacenamiento durable local cifrado y esquema de migraciones.
4. Añadir firma/autenticación de dispositivos y control anti-replay.
5. Definir autoridad temporal, drift y confianza del reloj.
6. Evaluar sincronización multi-dispositivo y recuperación ante pérdida/corrupción.
7. Después, interfaz avatar y captura voluntaria de mediciones.

## Referencias

- ISO/IEC 30173:2023, Digital twin — Concepts and terminology: https://www.iso.org/standard/81442.html
- Yaemsiri et al. (2010), Growth rate of human fingernails and toenails in healthy American young adults, DOI: 10.1111/j.1468-3083.2009.03426.x
- Current status of keratinized matrices in Toxicology: Comparison of hair and nails (2025): https://pmc.ncbi.nlm.nih.gov/articles/PMC11922689/
- MDN, Using Service Workers: https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API/Using_Service_Workers
