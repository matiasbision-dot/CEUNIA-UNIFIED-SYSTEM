# PULSO Ω 1.0
## Especificación funcional inicial

**Proyecto:** CEUNIA  
**Módulo:** PULSO Ω  
**Submódulos:** INTERLUDIO Ω, ZOOM ADAPTATIVO Ω  
**Estado:** especificación + prototipo web experimental  
**Versión:** 1.0  
**Criterio:** evidencia antes que afirmaciones.

## 1. Propósito

PULSO Ω explora una unidad de coordinación temporal entre movimiento, señales biológicas, atención e interacción digital. Su referencia inicial es un intervalo de un segundo y una distancia espacial de un metro por segundo.

La equivalencia «un paso = un latido = una respiración» se conserva como imagen orientadora del modelo, no como equivalencia fisiológica universal. Los ritmos humanos son variables e independientes y deben medirse por separado si se incorporan sensores.

## 2. Definiciones operativas

- **Pulso de referencia:** intervalo configurable, inicialmente 1.000 ms.
- **Paso:** evento motriz. La referencia espacial inicial es 1 m/s, ajustable y no universal.
- **Latido:** señal fisiológica opcional, solo con sensor y consentimiento.
- **Respiración:** señal fisiológica opcional, solo con sensor y consentimiento.
- **Foco:** estado de atención/interacción, aproximado en el prototipo por el campo activo y los eventos de interfaz.
- **Interludio:** intervalo entre un evento observado y la siguiente respuesta o decisión.
- **Zoom adaptativo:** reorganización de la vista para mantener visible el texto activo cuando aparece el teclado virtual.

## 3. Alcance de la versión 1.0

Incluye:
1. Reloj de referencia configurable.
2. Simulación separada de paso, latido y respiración.
3. Registro local en memoria de eventos de la sesión, sin envío de datos.
4. Detección heurística de reducción del viewport compatible con la aparición del teclado virtual.
5. Enfoque del campo de texto y ajuste de tamaño/posición de lectura.
6. Indicadores de latencia y eventos de interfaz.
7. Activación y desactivación manual del zoom.

No incluye:
- Diagnóstico médico ni inferencia de estado fisiológico.
- Medición real de pasos, pulso cardíaco o respiración sin sensores.
- Afirmaciones de sincronización biológica demostrada.
- Control del sistema operativo fuera de las capacidades del navegador.
- Medición o explicación física de la expansión cosmológica.

## 4. Arquitectura

`PULSO Ω`
- `CLOCK`: referencia temporal.
- `SIGNALS`: señales independientes y simuladas.
- `INTERLUDE`: intervalos entre eventos.
- `FOCUS`: campo activo y estabilidad de lectura.
- `ADAPTIVE_ZOOM`: respuesta al teclado y al viewport.
- `AUDIT`: eventos, latencias y configuración de la sesión.

## 5. Lógica del zoom

1. Observar `visualViewport.height` y `window.innerHeight`.
2. Detectar una reducción significativa del área visible (umbral inicial heurístico: 120 px).
3. Confirmar que un campo editable tiene foco.
4. Ajustar la región de lectura para que el texto activo quede visible.
5. No aplicar zoom si el usuario lo desactiva.
6. Al cerrar el teclado o perder el foco, restaurar la vista normal.
7. No interceptar ni ocultar el teclado virtual.

La detección del teclado es aproximada: navegadores y sistemas operativos varían. La versión de producción deberá probarse en Android, iOS y distintos navegadores.

## 6. Métricas

- `keyboard_detect_latency_ms`: tiempo entre cambio de viewport y detección.
- `focus_retention_rate`: proporción de pruebas en las que el campo mantiene el foco.
- `text_visibility_ratio`: proporción del área de texto visible durante la escritura.
- `manual_reposition_count`: correcciones manuales necesarias.
- `zoom_activation_count`: activaciones del zoom.
- `false_keyboard_detection_rate`: falsas detecciones.
- `signal_interval_ms`: intervalos simulados/medidos por cada canal, siempre separados.

## 7. Protocolo de validación

**Fase A, simulación:** comprobar temporizador, señales independientes, registro de eventos y controles.

**Fase B, interfaz móvil:** probar apertura/cierre del teclado, foco, scroll, orientación y cambios de tamaño en varios dispositivos.

**Fase C, accesibilidad:** evaluar legibilidad, tamaño, movimiento reducido, navegación por teclado y control manual.

**Fase D, señales reales opcionales:** integrar sensores únicamente con consentimiento explícito, permisos claros, minimización de datos y posibilidad de desconexión.

Criterio de aceptación inicial:
- El zoom no tapa el campo activo ni el teclado.
- El cursor no salta ni se pierde durante la escritura.
- El usuario puede desactivar la adaptación en todo momento.
- Las métricas distinguen simulación de medición real.
- Las pruebas se pueden repetir y comparar.

## 8. Punto Albedrío y privacidad

PULSO Ω puede sugerir o ejecutar únicamente ajustes de interfaz previamente autorizados por el usuario. No infiere intención ni toma decisiones personales. No transmite eventos fuera del dispositivo en esta versión.

## 9. Relación con el modelo «ahora»

La fórmula de referencia `1 m/s` se utiliza como parámetro conceptual de navegación humano-espacial. No representa la velocidad de expansión del universo. En cosmología, la expansión se expresa mediante relaciones entre distancia y velocidad de recesión, no mediante una velocidad universal fija de un metro por segundo.

## 10. Estado de evidencia

| Elemento | Estado |
|---|---|
| Modelo conceptual | Definido |
| Especificación funcional | Documentada |
| Demo web | Experimental |
| Detección del teclado | Heurística, pendiente de pruebas multidispositivo |
| Señales biológicas reales | No implementadas |
| Validación con usuarios | Pendiente |
| Hipótesis cosmológica | Metáfora/unidad conceptual, no validación física |

**Regla editorial:** nunca presentar señales simuladas como datos biométricos reales ni una prueba de interfaz como validación de una teoría física.
