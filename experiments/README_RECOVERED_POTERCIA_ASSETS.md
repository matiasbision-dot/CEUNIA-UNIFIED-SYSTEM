# Artefactos recuperados de la Biblioteca CEUNIA

Los archivos de este directorio preservan artefactos de experimentos previos. No se modificaron los originales durante la recuperación.

## MetaPotercia Ω v1.0
- `CEUNIA_MetaPotercia_Omega_v1.ipynb`: runner para Colab.
- `metapotercia_omega_v1.py`: benchmark sintético, cuatro familias y cinco brazos.
- Dependencias: numpy, pandas, matplotlib.
- Piloto por defecto: 20 semillas/familia. La corrida de 100 semillas es una configuración confirmatoria futura, no ejecutada por esta integración.
- Pesos y score compuesto provisionales.

## Poterciador Integrado v2
- `CEUNIA_POTERCIADOR_INTEGRADO_v2.py`: experimento prequential con 8 variantes.
- `results/CEUNIA_POTERCIADOR_INTEGRADO_v2_report.json`: reporte original.
- `results/CEUNIA_POTERCIADOR_INTEGRADO_v2_resultados.csv`: resultados por ejecución.
- 6.000 observaciones por semilla, tres semillas principales y tres semillas en una tarea sintética retenida.
- No se infiere eficacia real. El reporte muestra que Poterciador y Adaptativo tienen el mismo log-loss medio en la tarea principal, y que Integrado no es el mejor brazo.

Consultar `docs/CEUNIA_POTERCIA_SERENDIPIA_INTEGRATION_OMEGA1.md` para genealogía y lectura comparativa.
