# CEUNIA Business Scanner MVP v0.1

Herramienta local de diagnóstico inicial para ordenar oportunidades de IA y automatización.

## Ejecutar
Abrir `index.html` en un navegador moderno. No requiere dependencias, servidor ni API.

## Funcionalidad
- Captura sector y contexto mínimo de la organización.
- Registra tareas con frecuencia, minutos manuales, impacto, repetibilidad, riesgo y evidencia.
- Calcula un índice heurístico transparente y ordena oportunidades.
- Exporta JSON y CSV.
- No persiste datos: la sesión vive en memoria del navegador y se pierde al recargar.

## Fórmula
Índice = impacto (40%) + frecuencia (25%) + repetibilidad (20%) + tiempo manual acotado a 240 minutos (15%) − penalización de riesgo (8 puntos por nivel por encima de bajo).

La fórmula es una heurística inicial, no está calibrada ni validada con resultados de clientes. No equivale a ROI, ahorro, probabilidad de éxito ni recomendación autónoma de despliegue. Riesgos altos requieren revisión humana.

## Límites y privacidad
No hay backend, autenticación, IA conectada, almacenamiento remoto, CRM, pagos, ni ejecución de procesos. No introducir datos sensibles, personales, secretos ni confidenciales. Los informes se generan localmente por acción del usuario.

## Próxima validación
1. Pruebas unitarias de la fórmula y exportaciones.
2. Revisión de accesibilidad y seguridad del lado cliente.
3. Prueba con casos sintéticos y revisión de sensibilidad de ponderaciones.
4. Validación con 3 entrevistas de diseño antes de usarlo comercialmente.
5. Solo después, evaluar API, persistencia y CER de servidor.

**Estado:** prototipo funcional local; no es un producto SaaS ni un servicio productivo.