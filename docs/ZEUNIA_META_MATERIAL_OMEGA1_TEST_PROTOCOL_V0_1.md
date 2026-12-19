# ZEUNIA META-MATERIAL Ω1
## Protocolo de banco de pruebas y conjunto mínimo de datos

**Versión:** 0.1.0 · **Estado:** protocolo propuesto, pendiente de ejecución física.

### Objetivo
Caracterizar la respuesta eléctrica de muestras no biológicas de silicona con carga de grafito frente a deformación mecánica controlada. Este documento no afirma que CEUNIA ya haya construido o ensayado un prototipo.

### Seguridad y límites
- Usar materias primas comerciales con ficha técnica y SDS; respetar instrucciones del proveedor y evaluación de riesgos.
- Evitar generar o inhalar polvo de grafito. Aplicar controles de polvo, ventilación y protección apropiados.
- No improvisar disolventes, catalizadores, temperaturas ni proporciones.
- No probar sobre piel, personas, animales, alimentos, dispositivos médicos u organismos vivos.
- No conectar a personas ni a sistemas implantables. Ensayos por personal competente con instrumentación adecuada.

### Diseño y controles
Unidad experimental: muestra identificada individualmente. Definir réplicas y criterios de exclusión antes de medir. Controles mínimos: silicona sin carga, circuito/electrodos de referencia y muestra grafito-silicona. Registrar composición, lotes, granulometría declarada, geometría, curado y método de dispersión. No existe una concentración universal aplicable a todas las formulaciones.

### Instrumentación
Medidor de resistencia o adquisición apropiada; electrodos documentados; equipo que aplique deformación controlada; referencia independiente de deformación/desplazamiento; medición de temperatura y, cuando corresponda, humedad. Registrar modelo, serie, rango, resolución y calibración.

### Secuencia
1. Asignar sample_id y registrar materias primas, lotes y protocolo.
2. Medir dimensiones y documentar electrodos y conexiones.
3. Medir resistencia inicial bajo condiciones ambientales registradas.
4. Aplicar ciclos controlados de carga y descarga dentro del rango seguro definido para el ensayo.
5. Registrar simultáneamente timestamp UTC, deformación de referencia, resistencia y temperatura.
6. Repetir en controles y réplicas según plan predefinido.
7. Inspeccionar daños, deslizamiento de electrodos y cambios permanentes.
8. Exportar CSV bruto como solo lectura y calcular SHA-256.

No cambiar amplitud, velocidad, tiempos de espera o exclusiones a mitad del estudio sin registrar una desviación.

### CSV mínimo
Una fila por observación. Columnas obligatorias: timestamp_utc, sample_id, cycle, phase, strain, resistance_ohm, temperature_c. La deformación debe ser adimensional, no porcentaje. Fases recomendadas: loading, unloading, hold y baseline. Campos adicionales: humidity_pct, force_n, displacement_mm, instrument_id, calibration_id, operator_id, notes, protocol_version. No reemplazar faltantes por cero.

### Métricas
- Línea base R0, definida antes del ensayo.
- Cambio relativo (R-R0)/R0.
- Pendiente local o factor de galga solo si el régimen es interpretable.
- Error de ajuste, rango válido, histéresis carga-descarga, repetibilidad, deriva, respuesta y sensibilidad cruzada a temperatura.
- Informar curvas y variabilidad entre muestras; no resumir una respuesta no lineal con un único factor de galga.

### Memoria y metaobservación
Comparar calibración estática, compensación por temperatura, memoria temporal/detección de deriva y metaobservador con incertidumbre/abstención. Separar entrenamiento y prueba por sample_id y, si es posible, por lote. Nunca dividir filas correlacionadas de una misma muestra entre entrenamiento y prueba.

### CER y aceptación
Registrar experiment_id, sample_id, raw_file_sha256, protocol_version, analysis_version, instrument_id, calibration_id, timestamp_utc, condiciones, desviaciones, exclusiones, métricas, incertidumbre, operador y hashes encadenados. El hash detecta cambios posteriores, no prueba veracidad ni calibración.

No avanzar a integración hasta contar con datos brutos trazables, controles válidos, curvas carga/descarga, variabilidad entre muestras, evaluación de contactos/temperatura y análisis repetible. Ω1 termina con caracterización reproducible, no con una afirmación de inteligencia material.
