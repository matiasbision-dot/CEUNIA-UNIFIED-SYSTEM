# CEUNIA BIOCHRON Ω
## Tiempo digital orgánico y continuidad temporal de gemelos

**Estado:** especificación de arquitectura y propuesta de prototipo software. No representa una integración biométrica, BCI, robótica o espacial ya desplegada.

### Propósito
BIOCHRON Ω mantiene una referencia temporal persistente para gemelos digitales, avatares, robots y sistemas remotos durante los intervalos en que el usuario o el operador no están conectados. Combina tiempo cronológico verificable, ritmos biológicos estimados y evolución simulada del gemelo.

### Tres escalas temporales
1. **Cronológica:** fuente externa UTC, reloj monotónico durante la sesión y reconciliación al recuperar conectividad.
2. **Circadiana:** estimación de fase y regularidad mediante señales autorizadas de luz, sueño y actividad. No se infiere un diagnóstico.
3. **Orgánica acumulativa:** representación de cambios lentos, como crecimiento estimado de pelo y uñas, calibrada por individuo y marcada como simulación cuando no existe medición directa.

El pelo y las uñas están compuestos principalmente por queratina. Pueden contener elementos traza, incluido silicio, pero ni el silicio ni el carbono presentes en ellos constituyen un reloj preciso. Su crecimiento no sustituye un reloj cronológico ni permite deducir directamente la fase circadiana.

### Arquitectura
`Time Authority → Biochron State → Twin Memory → Metaobserver → Punto Albedrío → Authorized Actuator`

- **Time Authority:** marcas UTC, reloj monotónico, fuente y calidad de sincronización.
- **Biochron State:** zona horaria, fase circadiana estimada, intervalos de crecimiento e incertidumbre.
- **Twin Memory:** eventos, versiones, checkpoints y continuidad fuera de sesión.
- **Metaobserver:** compara estado esperado y observado, detecta deriva y datos obsoletos.
- **Punto Albedrío:** recomienda continuar, esperar, pedir confirmación o abstenerse.
- **Authorized Actuator:** ejecuta únicamente dentro de capacidades, permisos y límites explícitos.

### Modelo mínimo de datos
`timestamp_utc`, `monotonic_elapsed_ms`, `time_source`, `circadian_phase_estimate`, `circadian_confidence`, `hair_growth_model_mm`, `nail_growth_model_mm`, `model_calibration_date`, `twin_state_version`, `last_sync`, `drift_estimate`, `evidence_type` (measured | estimated | simulated | unknown), `consent_scope`, `retention_policy` y `provenance_hash`.

No almacenar imágenes biométricas ni datos fisiológicos identificables por defecto. Preferir variables derivadas, minimización, consentimiento granular, cifrado y borrado conforme a la política aplicable.

### Aplicaciones
- Avatares persistentes y realidad mixta.
- Gemelos digitales personales y de equipos.
- Robótica remota y operaciones con conectividad intermitente.
- Vehículos inteligentes y simuladores de movilidad.
- Gemelos de astronautas, hábitats, rovers y sistemas de misión.
- BCI multimodal como canal opcional de interacción, separado del motor temporal.

### Extensión NEURO-INTERFACE Ω
Una BCI puede aportar señales de atención o comandos entrenados, combinadas con mirada, voz, gestos y controles convencionales. La intención inferida no equivale a consentimiento ni a autorización. Para maniobras críticas se requieren confirmación explícita, límites de seguridad independientes, parada de emergencia y registro de decisión.

### Referencia de movilidad conceptual
La arquitectura puede evaluarse en un escenario inspirado en Mercedes-Benz VISION AVTR. No se afirma que VISION AVTR tenga una BCI integral, control mental libre o integración con CEUNIA. Cualquier implementación vehicular requiere validación funcional, homologación y seguridad automotriz.

### Aplicación espacial
BIOCHRON puede mantener estado temporal local durante ventanas sin comunicación y reconciliarlo con la autoridad temporal de misión al restablecer enlace. La autonomía robótica debe estar acotada por tarea, energía, incertidumbre, geocercas y procedimientos de recuperación.

### Métricas de evaluación
- Error de sincronización y deriva temporal.
- Recuperación de estado tras desconexión.
- Integridad y trazabilidad del historial.
- Error de estimación circadiana, cuando exista referencia validada.
- Diferencia entre medición real y simulación.
- Tasa de falsas interpretaciones de intención en BCI.
- Intervenciones seguras, abstenciones correctas y fallos de autorización.

### MVP propuesto
1. Reloj UTC + reloj monotónico y persistencia local.
2. Simulador de avatar con evolución de pelo/uñas etiquetada como simulada.
3. Eventos y checkpoints con hash de integridad.
4. Desconexión/reconexión con reconciliación temporal.
5. Panel de deriva, incertidumbre y evidencia.
6. Pruebas automatizadas para desfase, reinicio, duplicados y datos faltantes.

### Criterio de madurez
Concepto → especificación → prototipo simulado → prueba controlada → validación independiente → integración real. No promocionar una etapa como si fuera la siguiente.
