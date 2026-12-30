# CEUNIA Ω / ZEUNIA Ω — Integración Sensorial v1.0

**Dominio:** CEUNIA_PLATFORM  
**Módulos relacionados:** ZEUNIA META-MATERIAL Ω, CEUNIA INTER-IA, Metaobservador, Punto Albedrío, CER y Memoria Verificable.  
**Estado:** contrato de software y evaluación local existentes; en la rama de integración se incorpora además un adaptador probado hacia el Metaobservador Ω³ y CER. No implica hardware conectado ni ensayo físico.

## 1. Decisión de arquitectura

ZEUNIA aporta la capa material-sensorial; CEUNIA aporta la capa de interpretación, gobierno, memoria, coordinación y trazabilidad. No se duplican motores ni se crea un segundo sistema de decisión.

```text
Material / sensor
  → adquisición y calibración
  → adaptador de transporte
  → contrato SensorObservation
  → Metaobservador CEUNIA
  → Punto Albedrío (recomendación)
  → CER / Memoria Verificable
  → panel y revisión humana
```

La primera aplicación recomendada es sensado flexible de deformación con compuesto grafito-silicona, siguiendo el antecedente publicado de sensores silicona-grafito para robótica blanda. La contribución que se debe probar es la calidad del sistema integrado: calibración versionada, diagnóstico de deriva, memoria, incertidumbre y abstención.

## 2. Comparación de tecnologías y decisión

| Tecnología | Función | Ventaja | Límite / decisión |
|---|---|---|---|
| MQTT 5 | Transporte de telemetría | Ligero, pub/sub, apto para edge | Elegido para el primer prototipo |
| OGC SensorThings API 2.0 | Modelo/API interoperable de observaciones | Semántica común, HTTP y MQTT | Adaptador de interoperabilidad en fase posterior |
| OPC UA | Integración industrial con PLC/SCADA | Modelo de información y operaciones industriales | Incorporar cuando exista piloto industrial |
| Sparkplug B | Convenciones industriales sobre MQTT | Estado de nodos/dispositivos y payloads interoperables | Evaluar con gateways industriales existentes |
| Node-RED | Orquestación visual de flujos | Prototipado rápido y edge | Herramienta auxiliar, no núcleo de decisión |
| ThingsBoard | Gestión IoT, telemetría y dashboards | Gestión de dispositivos, reglas y edge | Opcional; no duplicar su telemetría en CEUNIA |
| CEUNIA | Metaobservación, PA, CER, coordinación | Gobierno independiente del proveedor | Núcleo de evaluación y trazabilidad |

**Decisión:** no construir un broker, SCADA ni plataforma IoT propia. Para la primera prueba, usar un publicador MQTT simulado o ESP32/Raspberry Pi, un broker existente y el adaptador CEUNIA. Adoptar el modelo SensorThings cuando se necesite intercambiar observaciones con otros sistemas. En planta industrial, consumir OPC UA a través de un gateway y no conectarse directamente a PLCs desde el prototipo.

## 3. Contrato de observación

El contrato Python inicial se implementa en `ceunia_integrations/sensorial.py`.

Campos mínimos:
- `sensor_id`: identificador técnico no personal.
- `observed_at`: timestamp ISO-8601 con zona horaria.
- `value` y `unit`: valor y unidad explícita.
- `source_kind`: `measured` o `simulated`; nunca mezclarlos silenciosamente.
- `calibration_id`: calibración aplicable; si falta, el Metaobservador se abstiene.
- `temperature_c`: covariable opcional.
- `reference_value`: referencia independiente opcional.

La implementación actual valida los datos, compara contra una línea base declarada y produce una recomendación consultiva. No procesa series temporales, no aprende umbrales, no controla actuadores y no llama a servicios externos.

## 4. Punto Albedrío y política fail-closed

- `CONTINUE`: observación dentro del umbral y con calibración declarada.
- `RECALIBRATE`: observación fuera del umbral declarado.
- `ABSTAIN`: falta calibración o la observación no es verificable.

Estas salidas no autorizan acciones físicas. El operador decide y cualquier operación con efectos externos requiere autorización independiente. Un umbral de 3 desviaciones estándar es solo un valor inicial configurable, no un criterio científico universal.

## 5. CER y procedencia

Cada evento conserva origen medido/simulado, sensor, tiempo, calibración, evaluación, referencia previa y hash de contenido. SHA-256 detecta cambios respecto del contenido hasheado; no certifica autoría, exactitud instrumental, calibración ni fecha confiable.

No registrar secretos, prompts, datos personales ni información sensible innecesaria.

## 6. Experimento mínimo y comparación

### Diseño
1. Usar un sensor comercial de deformación como referencia.
2. Probar muestras grafito-silicona y un control no conductor.
3. Registrar deformación de referencia, resistencia, temperatura, ciclos y calibración.
4. Separar entrenamiento y evaluación por muestra/lote, no por filas aleatorias.
5. Comparar cuatro condiciones: calibración estática; compensación térmica; memoria temporal; Metaobservador con abstención.

### Métricas
MAE/RMSE, sensibilidad local, histéresis carga-descarga, deriva por ciclo, repetibilidad entre muestras, latencia, falsas alarmas, detección de deriva, abstención correcta y costo por punto medido.

### Criterio de éxito
La capa CEUNIA solo se promueve si mejora una métrica de fiabilidad o reduce errores/decisiones inválidas frente al baseline, sin deteriorar de forma inaceptable latencia, costo o falsas alarmas. Umbrales numéricos se fijan antes del ensayo según la aplicación y el sensor de referencia.

## 7. Secuencia de integración

1. **Local/simulado:** contrato de datos, evaluación y CER.
2. **Banco físico:** sensor, acondicionamiento, ADC, calibración y referencia independiente.
3. **Edge:** MQTT con autenticación y TLS; buffers y recuperación ante desconexión.
4. **Interoperabilidad:** SensorThings API para observaciones; OPC UA/Sparkplug cuando lo requiera el entorno industrial.
5. **Producto:** dashboard CEUNIA Studio, alertas consultivas, exportación CER y piloto controlado.

## 8. Riesgos y controles

- Material: dispersión, fatiga, histéresis, humedad y temperatura.
- Electrónica: contactos, ruido, resolución ADC y deriva.
- Datos: timestamps incorrectos, unidades ausentes, pérdida y duplicados.
- IA: fuga entre muestras, sobreajuste y falsas alarmas.
- Seguridad: no conectar actuadores ni PLCs en el primer piloto.
- Gobierno: PA recomienda; no concede permisos ni ejecuta.

## 9. Estado honesto

- Investigación documental ZEUNIA grafito-silicona: existente en el repositorio.
- Contrato de observación y evaluación local: añadido como prototipo.
- Pruebas automatizadas del contrato: añadidas; su ejecución en CI debe verificarse.
- Sensor físico, broker, gateway, SensorThings, OPC UA y ThingsBoard: no conectados por este cambio.
- Ventaja sobre baseline y validación experimental: pendiente.

## Referencias técnicas

- OGC SensorThings API 2.0: https://docs.ogc.org/is/23-019/23-019.html
- OGC SensorThings API: https://www.ogc.org/standards/sensorthings/
- Node-RED: https://nodered.org/about/
- ThingsBoard integrations: https://thingsboard.io/docs/user-guide/integrations/
- ThingsBoard OPC UA: https://thingsboard.io/docs/user-guide/integrations/opc-ua/
- Eclipse Sparkplug FAQ: https://sparkplug.eclipse.org/about/faq/
