# CEUNIA Ω Learning Continuum v1.0

**Estado:** rama de integración experimental. No fusionado en `main`.  
**Propósito:** establecer un contrato común para evaluar evidencia de módulos heterogéneos sin confundir métricas, dominios ni niveles de validación.

## Decisión arquitectónica

PACR v0.4 y Potercia v2 no comparten actualmente el mismo espacio de tareas:
- PACR v0.4: predicción probabilística binaria, log-loss y detección de deriva.
- Potercia v2: predicción sobre series temporales sintéticas, MAE/MSE y selección de candidatos.

Por lo tanto, no se deben combinar directamente sus puntuaciones. La integración se realiza mediante adaptadores que producen registros normalizados de evidencia. Solo se comparan registros que coinciden en dominio, familia de tarea, protocolo, cohorte de comparación, métrica, unidad, dirección de optimización y alcance.

## Componentes

1. **PACR v0.4:** permanece como motor adaptativo en su dominio de clasificación y deriva.
2. **Potercia / MetaPotercia v2:** permanece como experimento de series temporales. La evidencia disponible prioriza MetaPotercia como hipótesis de investigación, no como política productiva.
3. **NEOGÉNESIS + PA:** registra evaluación y decisión en una cadena append-only SHA-256. PA no ejecuta acciones ni autoriza despliegues.
4. **Learning Continuum:** contrato de evidencia y puerta de comparabilidad entre módulos.
5. **Learning Ω EXP-001:** continúa como laboratorio de metaaprendizaje, separado hasta demostrar transferencia.

## Contrato de evidencia

Cada adaptador entrega:
- identidad del módulo y versión de protocolo;
- dominio y familia de tarea;
- cohorte de comparación, que identifica las mismas semillas, muestras o unidades emparejadas;
- métrica, unidad y dirección (menor/mayor es mejor);
- valor y tamaño muestral;
- nivel de evidencia: provisional, verificada, negativa o desconocida;
- alcance: sintético, offline o producción;
- fecha ISO-8601 con zona horaria;
- hash del artefacto y referencias cuando existan;
- limitaciones explícitas.

## Reglas de evaluación

- Si dominio, familia, protocolo, cohorte, métrica, unidad, dirección o alcance no coinciden, el par es **incomparable**.
- La evidencia provisional o desconocida produce **HOLD**.
- La evidencia negativa se conserva y no se transforma en resultado favorable.
- Un resultado sintético favorable queda etiquetado **SYNTHETIC_ONLY**.
- Un resultado favorable fuera del entorno sintético solo puede pasar a **REVIEW_REQUIRED**.
- Ningún estado autoriza promoción, automodificación o despliegue.

El cálculo de diferencia es descriptivo. Esta capa no sustituye intervalos de confianza, corrección por comparaciones múltiples, análisis de transferencia ni revisión independiente.

## Ciclo de integración

`Adaptador de dominio → Registro de evidencia → Puerta de comparabilidad → Evaluación → Punto Albedrío → Revisión humana`

Los resultados de acción, si existieran, deben proceder de un proceso externo autorizado y registrarse como eventos separados. Este paquete no ejecuta acciones.

## Validación inicial

Las pruebas cubren:
- validación de registros y timestamps;
- rechazo de métricas no finitas;
- incompatibilidad entre dominios y cohortes;
- preservación de evidencia negativa;
- retención de evidencia provisional;
- orientación de métricas;
- registro de evaluación y PA;
- integridad de la cadena y ausencia de ejecución automática.

Estas pruebas verifican el contrato de software. No demuestran mejora predictiva real ni transferencia entre dominios.

## Próximas puertas

1. Ejecutar CI en esta rama.
2. Crear adaptadores específicos PACR y Potercia sin mezclar sus métricas.
3. Añadir pruebas de equivalencia de protocolos y trazabilidad de artefactos.
4. Evaluar transferencia en un generador o dominio independiente.
5. Solicitar revisión antes de considerar cualquier fusión.

## Seguridad y reversibilidad

La rama parte del commit actual de `main`; no modifica `main`, no fusiona PRs existentes y no cambia rutas productivas. La promoción queda fuera del alcance de este módulo.
