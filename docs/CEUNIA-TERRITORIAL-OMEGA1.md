# CEUNIA TERRITORIAL Ω1

## Propósito
Prototipo determinista y sintético para explorar agentes digitales (Dots) en territorios virtuales asociados a actividades del Club Social Albedrío. Incluye una primera puerta de decisión inspirada en Punto Albedrío.

No integra Pokémon GO, GPS, mapas comerciales, realidad aumentada, redes sociales ni servicios externos. No accede a ubicaciones reales, no contacta personas y no ejecuta acciones físicas.

## Modelo
- Territorio: espacio lógico con identificador, actividad y capacidad.
- Dot: agente con identidad, territorio de referencia, intereses, permisos, fiabilidad y nivel de autonomía declarado.
- Propuesta: actividad solicitada con participantes, confianza, riesgo y permiso requerido.
- Punto Albedrío: produce CONTINUE, COOPERATE, WAIT o STOP.
- Registro: cada evaluación genera un evento estructurado y reproducible.

## Reglas Ω1
1. Validar agente y territorio.
2. Detener si falta el permiso explícito.
3. Detener si riesgo >= 0.75.
4. Esperar si la capacidad territorial es insuficiente.
5. Esperar si confianza < 0.55.
6. Recomendar cooperación si la actividad no coincide con los intereses.
7. Continuar si se cumplen las condiciones.

Utilidad heurística (no es probabilidad ni métrica validada):
0.40 * fiabilidad + 0.25 * confianza + 0.20 * coincidencia_interés + 0.15 * (1 - riesgo).

Los niveles de autonomía son metadatos experimentales; no habilitan permisos ni acciones. Los permisos explícitos siempre prevalecen.

## Ejecución
Desde la raíz:
```bash
python -m unittest discover -s tests -p 'test_territorial_omega.py' -v
python -m ceunia.territorial_omega
```

La demo usa tres territorios ficticios y tres agentes ficticios.

## Métricas
Cantidad de propuestas, conteo de decisiones, tasa de propuestas elegibles y registro de motivo, riesgo, confianza, utilidad y permiso revisado. Describen el simulador; no demuestran mejora social, seguridad ni autonomía.

## Próxima validación
1. Comparar baseline sin puerta de evaluación con versión que incorpora Punto Albedrío.
2. Generar escenarios contrabalanceados con semilla fija.
3. Medir falsos CONTINUE, WAIT innecesarios, STOP justificados, cooperación útil y latencia.
4. Informar diferencias absolutas e intervalos de confianza.
5. Separar datos sintéticos, pruebas controladas y datos reales.
6. Antes de un piloto real: consentimiento, minimización de datos, privacidad, moderación, accesibilidad y permisos del espacio.

## Gobernanza y límites
- Ningún agente adquiere propiedad sobre un lugar físico.
- La ubicación personal no forma parte de Ω1.
- Participación y salida voluntarias.
- Ninguna acción externa se ejecuta desde este módulo.
- Las recomendaciones no sustituyen autorizaciones humanas.
- No se infiere conciencia subjetiva de la memoria o persistencia de un agente.

## Estado de evidencia
Prototipo de software y pruebas unitarias sobre escenarios sintéticos. No es validación de campo ni producto desplegado.
