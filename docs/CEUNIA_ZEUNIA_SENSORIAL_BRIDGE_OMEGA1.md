# ZEUNIA → CEUNIA Ω³ · Puente Sensorial Ω1

**Estado:** adaptador local implementado en rama de integración; sin hardware ni transporte conectados.  
**Módulo:** `ceunia/integration/sensory_meta_observer.py`  
**Entrada:** `ceunia_integrations/sensorial.py`  
**Pruebas:** `tests/test_sensory_meta_observer.py`

## Decisión de arquitectura

ZEUNIA conserva la capa material-sensorial. CEUNIA conserva el Metaobservador Ω³, el Punto Albedrío consultivo y CER. El puente no crea otro motor de observación ni un sistema de decisión paralelo.

```text
Sensor / simulador
  → SensorObservation
  → calibración y evaluación local
  → recomendación PA (CONTINUE / RECALIBRATE / ABSTAIN)
  → evento CER con hash
  → observación singular Ω¹
  → Metaobservación CEUNIA Ω³
```

## Integridad epistemológica

- `measured` se conserva como `OBSERVED`, nunca como validación independiente del instrumento.
- `simulated` se conserva como `SIMULATED` y no incrementa evidencia observada.
- La ausencia de calibración produce `UNKNOWN` y recomendación `ABSTAIN`.
- Una lectura fuera del umbral produce recomendación consultiva `RECALIBRATE`.
- El hash CER permite detectar cambios del contenido hasheado; no prueba autoría, calibración ni verdad física.
- El adaptador no controla actuadores, no modifica umbrales, no persiste registros y no autoriza acciones.

## Pruebas reproducibles

```bash
python -m unittest discover -s tests -p 'test_sensorial_integration.py' -v
python -m unittest discover -s tests -p 'test_sensory_meta_observer.py' -v
python -m unittest discover -s tests -v
```

La suite del puente cubre entradas medidas, simuladas y no verificables, procedencia CER, abstención, recalibración y ausencia de órdenes físicas.

## Próxima etapa física

1. Seleccionar sensor y material comercial documentado.
2. Calibrar contra referencia independiente y registrar incertidumbre.
3. Capturar datos mediante un gateway aislado; MQTT 5 es transporte inicial recomendado.
4. Mantener primero simulación y lectura; sin actuadores ni PLC.
5. Comparar baseline estático, memoria y metaobservación mediante protocolo preregistrado.
6. Solo después evaluar SensorThings API u OPC UA según el entorno real.

**Madurez:** integración de software local y pruebas automatizadas. No demuestra un sensor físico conectado, rendimiento material, mejora experimental ni operación industrial.
