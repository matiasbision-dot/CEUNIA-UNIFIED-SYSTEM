# CEUNIA MIDI Ω | Acoplamiento Alquímico y Modo Presencia
## Especificación funcional y protocolo experimental v1.0

**Estado:** SPECIFICATION / PROPOSED  
**Madurez:** diseño documentado; no implica implementación ni interoperabilidad física probada.  
**Ámbito:** MIDI 1.0/2.0, UMP, OSC y adaptadores de control compatibles.  
**Principio rector:** la resonancia invita; la reciprocidad confirma; el consentimiento habilita; la coevolución transforma.

## 1. Objetivo

Definir un protocolo superior de descubrimiento, reconocimiento, exploración, negociación, sincronización y colaboración musical entre participantes humanos, instrumentos, dispositivos y agentes de software. El protocolo debe permitir que un participante que llega se incorpore sin imponer una identidad sonora común, sin conceder acceso por mera compatibilidad y sin perder trazabilidad.

«Acoplamiento alquímico» es aquí una metáfora de diseño para describir una relación musical emergente y recíproca. No designa una interacción física no convencional ni una transmutación material demostrada.

## 2. Alcance y límites

- MIDI transporta eventos y control musical; no transporta audio ni energía acústica.
- MIDI Ω es una capa de coordinación y gobernanza sobre transportes existentes, no un reemplazo de MIDI.
- El audio, la señal eléctrica, CV/Gate, OSC y el movimiento mecánico requieren adaptadores y mediciones propias.
- La compatibilidad rítmica, armónica o tímbrica no autentica una identidad ni autoriza acciones.
- La intuición puede proponer; la percepción y las métricas corrigen; la persona conserva la decisión.
- Ningún resultado de este documento demuestra conciencia subjetiva en sistemas artificiales.

## 3. Entidades y roles

1. **Participante:** persona, instrumento, dispositivo o agente que solicita incorporarse.
2. **Anfitrión:** sesión o conjunto que recibe la solicitud.
3. **Adaptador:** traduce entre protocolos o capacidades declaradas.
4. **Metaobservador:** registra estados, métricas, anomalías y evidencia.
5. **Punto Albedrío (PA):** checkpoint consultivo que recomienda aceptar, explorar, esperar, aislar o rechazar.
6. **Operador humano:** autoridad para conceder permisos sensibles y resolver excepciones.

Una entidad puede desempeñar más de un rol, pero identidad, capacidades y permisos deben mantenerse separados.

## 4. Máquina de estados de conexión

`DISCOVERED → IDENTIFIED → AUTHENTICATED → CAPABILITY_EXCHANGED → PROBING → MUTUAL_REVIEW → AUTHORIZED → SYNCHRONIZED → ACTIVE`

Estados alternativos y terminales:
- `QUARANTINED`: se permite inspección limitada, sin despacho de eventos sensibles.
- `REJECTED`: solicitud rechazada.
- `REVOKED`: autorización retirada.
- `DEGRADED`: conexión activa con calidad insuficiente; se reduce alcance o se pausa.
- `DISCONNECTED`: sesión terminada.

Las transiciones son explícitas y registradas. Una señal musical compatible no puede saltar estados de identidad, autenticación o autorización.

## 5. Flujo de incorporación recíproca

### 5.1 Descubrimiento
Detectar la presencia y el transporte disponible sin enviar mensajes que puedan activar acciones externas. Registrar origen, timestamp monotónico, transporte y versión del adaptador.

### 5.2 Identidad y autenticación
Asignar un identificador de sesión no secreto. Autenticar mediante credenciales o mecanismo criptográfico del entorno. No usar nombre de dispositivo, timbre, frecuencia, dirección MIDI ni metadatos declarados como prueba suficiente de identidad.

### 5.3 Intercambio de capacidades
Cada participante declara, como mínimo:
- protocolos y versiones;
- mensajes/eventos que puede emitir y recibir;
- canales, rangos, resolución y perfiles admitidos;
- reloj disponible y precisión estimada;
- latencia y jitter medidos o declarados;
- capacidades de audio/control separadas;
- límites de tasa y recursos;
- permisos solicitados y restricciones;
- opción de participación, pausa y desconexión.

Las capacidades declaradas se etiquetan como `DECLARED` hasta ser verificadas.

### 5.4 Exploración segura
Realizar una prueba de baja energía y alcance limitado, preferentemente en canal aislado o entorno sandbox. Utilizar patrones de prueba que no disparen notas, cambios de programa, transporte o actuadores inesperados. La prueba debe poder cancelarse inmediatamente.

### 5.5 Evaluación mutua
Calcular compatibilidad técnica y musical por separado. Cada lado puede aceptar, proponer una adaptación, solicitar otra prueba o retirarse. La puntuación nunca sustituye el consentimiento.

### 5.6 Autorización
Aplicar permisos mínimos necesarios, con expiración, alcance, límites de tasa y revocación. Las acciones de alto impacto requieren confirmación humana explícita.

### 5.7 Sincronización y actividad
Acordar reloj maestro o estrategia distribuida, tolerancia de fase, compensación de latencia y comportamiento ante pérdida de reloj. Activar únicamente los mensajes autorizados.

## 6. Modelo de acoplamiento

Mantener dos vectores distintos:

**Compatibilidad técnica**
- `protocol_compatibility`
- `clock_compatibility`
- `latency_budget`
- `message_safety`
- `capability_overlap`

**Afinidad musical exploratoria**
- `rhythmic_fit`
- `harmonic_fit`
- `timbre_complementarity`
- `dynamic_complementarity`
- `temporal_responsiveness`
- `mutual_adaptation`

Cada variable normalizada entre 0 y 1 debe incluir método, ventana temporal, confianza, muestra y condición de medición. Los valores desconocidos permanecen `null), nunca se convierten automáticamente en cero ni en una aprobación.

Una puntuación exploratoria orientativa puede ser:

`A = w_r R + w_h H + w_t T + w_d D + w_s S + w_m M`

con pesos versionados cuya suma sea 1. No hay pesos universales: deben calibrarse para el caso de uso. La afinidad no se utiliza para autenticar, autorizar ni clasificar el valor de una persona.

## 7. MODO PRESENCIA Ω

El objetivo es reducir la carga consciente innecesaria sin apagar la escucha ni la capacidad de rectificación.

Ciclo:
`PERCEIVE → RESONATE → ANTICIPATE → EMIT → LISTEN_BACK → ADAPT`

Reglas:
- la anticipación genera propuestas, no compromisos irreversibles;
- la escucha posterior corrige el modelo predictivo;
- los silencios y la no intervención son resultados válidos;
- el sistema debe poder volver a un modo manual o neutral;
- las predicciones deben distinguirse de los eventos realmente recibidos.

## 8. Sincronización, latencia y MicroMotion

MIDI Clock y timestamps pueden coordinar eventos, pero no garantizan por sí solos sincronía perceptual o mecánica. Medir por separado:
- latencia de ida y vuelta;
- jitter (dispersión de latencia);
- error de fase;
- deriva de reloj;
- pérdida, duplicación y reordenamiento de eventos;
- tiempo de recuperación tras interrupción.

MicroMotion Ω se aplica solo cuando existe hardware con partes móviles o transductores. Minimizar desplazamiento no equivale automáticamente a maximizar transferencia de energía. Para subsistemas físicos, medir eficiencia como energía útil de salida / energía de entrada, junto con temperatura, vibración, distorsión, estabilidad y límites seguros. No atribuir estas métricas al transporte MIDI.

## 9. Seguridad y privacidad

- autenticación mutua cuando el transporte y el entorno lo permitan;
- autorización por capacidad y mínimo privilegio;
- aislamiento inicial de participantes nuevos;
- protección anti-replay y control de secuencia cuando corresponda;
- límites de tasa y validación de mensajes;
- revocación inmediata y lista de capacidades prohibidas;
- no almacenar claves, tokens ni datos personales en CER;
- consentimiento granular para grabación, análisis o retención de audio;
- por defecto, registrar metadatos mínimos y métricas agregadas;
- no activar Session Replay ni captura de audio de forma implícita.

## 10. Contrato de evento propuesto

Ejemplo ilustrativo; no constituye por sí solo un mecanismo de seguridad:

```json
{
  "schema": "ceunia.midi-omega.event.v1",
  "session_id": "session-example",
  "participant_id": "participant-example",
  "event_id": "event-0001",
  "sequence": 1,
  "timestamp_monotonic_ns": 123456789,
  "state": "PROBING",
  "transport": "MIDI2_UMP",
  "event_type": "CAPABILITY_PROBE",
  "capabilities": {
    "send": ["NOTE_ON", "NOTE_OFF", "CC"],
    "receive": ["NOTE_ON", "NOTE_OFF", "CC"],
    "clock": ["MIDI_CLOCK"],
    "audio": false
  },
  "evidence_status": "DECLARED",
  "consent": {
    "probe": true,
    "record_audio": false,
    "retain_audio": false
  },
  "authorization_scope": ["isolated_probe"],
  "pa_recommendation": "CONTINUE_LIMITED_PROBE"
}
```

La autenticación, integridad y autorización deben implementarse en la capa de transporte/seguridad. No confiar en campos JSON autodeclarados.

## 11. Punto Albedrío

PA opera como control consultivo:
- `CONTINUE`: avanzar dentro de permisos existentes;
- `PROBE`: explorar con límites;
- `WAIT`: esperar más evidencia;
- `ADAPT`: negociar otro protocolo, reloj o mapeo;
- `ISOLATE`: mantener en cuarentena;
- `HUMAN_REVIEW`: solicitar decisión humana;
- `REVOKE`: recomendar revocación ante riesgo o retirada de consentimiento.

PA no concede permisos ni eleva privilegios. La decisión autorizada debe registrarse por separado de la recomendación.

## 12. Métricas de aceptación

| Dimensión | Métrica | Criterio inicial |
|---|---|---|
| Descubrimiento | tiempo hasta detección | medido, sin umbral universal |
| Seguridad | transiciones no autorizadas | 0 en pruebas |
| Consentimiento | acciones fuera del alcance consentido | 0 |
| Sincronía | latencia, jitter y error de fase | umbrales por caso de uso |
| Integridad | eventos perdidos/duplicados/reordenados | medidos y dentro del presupuesto |
| Recuperación | tiempo para volver a estado estable | medido |
| Musical | coordinación y continuidad percibida | prueba ciega/participativa |
| Reciprocidad | aceptación/retirada bilateral | ambas partes pueden retirarse |
| Energía física | eficiencia del subsistema | solo si se mide hardware físico |
| Trazabilidad | eventos críticos con CER | 100% de los eventos definidos como críticos |

Los umbrales se fijarán después de medir un baseline; no se inventan resultados ni se eligen retrospectivamente para declarar éxito.

## 13. Plan de implementación priorizado

**P0 — Contrato y simulador**
- definir esquemas versionados;
- máquina de estados determinista;
- participantes simulados;
- consentimiento, PA y CER;
- pruebas de transiciones inválidas y revocación.

**P1 — Adaptador MIDI**
- enumeración de puertos;
- MIDI 1.0 primero;
- MIDI 2.0/UMP cuando el stack lo soporte;
- canal de prueba aislado;
- parser defensivo y límites de tasa.

**P2 — Sincronización**
- clock monitor;
- latencia/jitter;
- drift y recuperación;
- replay determinista de sesiones.

**P3 — Afinidad musical**
- extracción de rasgos no invasiva;
- evaluación por ventanas;
- feedback mutuo;
- comparación contra baseline sin acoplamiento.

**P4 — Hardware y producción**
- OSC/CV/audio según adaptadores;
- medición de transductores y MicroMotion;
- threat model, revisión de seguridad y pruebas con dispositivos reales;
- consentimiento explícito para cualquier captura.

## 14. Matriz mínima de pruebas

1. participante compatible y autorizado;
2. participante compatible pero no autenticado;
3. participante autenticado que solicita permisos excesivos;
4. retirada de consentimiento durante la sesión;
5. reloj ausente o con deriva;
6. mensajes duplicados, fuera de orden o malformados;
7. latencia/jitter fuera de presupuesto;
8. pérdida de conexión y reconexión;
9. participante en cuarentena que intenta emitir eventos activos;
10. adaptación de protocolo con preservación de identidad y permisos;
11. dos participantes musicalmente distintos que logran complementariedad;
12. dos participantes muy similares que no logran una colaboración útil.

## 15. Evidencia y CER

Cada sesión debe registrar:
- versión del protocolo, adaptadores y configuración;
- identificadores seudónimos;
- transiciones de estado;
- consentimiento y cambios;
- métricas con ventana, unidad y método;
- recomendaciones PA y decisión final;
- anomalías, desconexiones y revocaciones;
- hashes de artefactos de prueba cuando proceda.

Separar `DECLARED`, `OBSERVED`, `TESTED`, `REPRODUCED` y `INDEPENDENTLY_VERIFIED`. Un hash demuestra integridad del contenido hasheado, no autoría, consentimiento ni veracidad de una afirmación.

## 16. Criterio de finalización

La especificación se considera lista para pasar a prototipo cuando:
- estados y transiciones tienen tests;
- permisos y consentimiento son verificables;
- el simulador reproduce sesiones;
- los eventos críticos se registran;
- el protocolo falla de forma segura ante identidad, reloj o mensajes inválidos.

La implementación no se considera lista para producción hasta superar pruebas con dispositivos reales, revisión de seguridad, validación de interoperabilidad y evaluación humana de la experiencia musical.

## 17. Decisión arquitectónica

Construir primero un **kernel local, offline-first y determinista**. Incorporar participantes por adaptadores reemplazables. Mantener el plano musical separado del plano de seguridad y del plano de energía física. Registrar evidencia en CER y mantener PA consultivo.

**Resultado esperado:** una red musical capaz de recibir singularidades, explorar relaciones sin imponerlas y producir coordinación emergente, manteniendo libertad, consentimiento, trazabilidad y control humano.
