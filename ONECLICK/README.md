# CEUNIA ONECLICK
## Documento de concepto y trazabilidad inicial

**Marca:** ONECLICK — All in one click.  
**Autor y proponente:** Néstor Matías de la Peña (también identificado públicamente como Néstor de la Peña)  
**Proyecto:** CEUNIA ONECLICK  
**Versión:** 0.2  
**Fecha de declaración inicial informada por el autor:** 23 de octubre de 2026  
**Estado:** concepto documentado y prototipo inicial de interfaz; no implica producto comercial operativo ni integraciones externas verificadas.

### 1. Concepto

**ONECLICK — All in one click.** ONECLICK propone una interfaz universal que permite iniciar pedidos de servicios desde una misma experiencia. La persona expresa qué necesita; el sistema interpreta la intención, solicita únicamente los datos imprescindibles, presenta alternativas y, cuando existan integraciones autorizadas y disponibles, acompaña el proceso hasta la confirmación.

Principio de experiencia: **máxima resolución con mínima expresión**.

Ejemplos de categorías futuras: transporte, comida, alojamiento, reservas, entregas y entradas.

### 2. Primera fase piloto: categoría y proveedor verificables

ONECLICK se diseña desde el inicio como experiencia multi categoría. El primer piloto operativo no queda atado a transporte: se seleccionará la categoría para la que exista un proveedor dispuesto, una API o sandbox autorizado y condiciones suficientes para probar lectura/cotización de forma segura.

Flujo previsto:

1. La persona activa ONECLICK y expresa una necesidad.
2. El sistema identifica la categoría y solicita solo los datos imprescindibles.
3. Con permiso explícito, obtiene ubicación u otros datos necesarios para esa solicitud.
4. Consulta proveedores compatibles y normaliza las ofertas con fuente, moneda, precio total y vigencia.
5. Compara alternativas y explica la recomendación.
6. La persona elige y confirma el handoff o la operación permitida.
7. Se verifica el resultado con el proveedor.

La disponibilidad en tiempo real, los precios y la contratación requieren integraciones reales con proveedores. Este documento no afirma que esas integraciones ya existan.

### 3. Principio económico-operativo

- **Datos:** mínima información necesaria.
- **Recursos:** máxima optimización de capacidades disponibles.
- **Objetivo:** resultado preciso al menor costo posible.

La optimización debe minimizar datos, recursos, tiempo y costo, y maximizar precisión, calidad, coherencia y satisfacción, siempre sujeta a seguridad, privacidad, consentimiento, autorización y viabilidad.

### 4. Principios de producto

- **Una entrada universal:** una interfaz conversacional común para diferentes necesidades.
- **Consentimiento:** ubicación, datos personales y pagos solo con autorización clara.
- **Transparencia:** mostrar precio, condiciones, proveedor y límites antes de confirmar.
- **Elección de la persona:** no contratar ni cobrar sin confirmación expresa.
- **Diseño por etapas:** validar transporte primero y ampliar categorías solo después de comprobar la fase inicial.
- **Trazabilidad:** documentar decisiones, versiones, pruebas y cambios.

### 5. Hipótesis comercial

Se exploró como hipótesis un modelo de monetización por uso y/o acuerdos con proveedores. La idea de cobrar USD 1 por clic es una propuesta comercial no validada: debe probarse con usuarios, costes operativos, conversión, acuerdos con proveedores y obligaciones legales antes de considerarse viable.

### 6. Optimización multi categoría

- [Plan de optimización multi categoría v1.0](OPTIMIZATION_MULTI_CATEGORY_V1.md): arquitectura común, contratos de solicitud/oferta, categorías, flujo de usuario, economía de datos, ranking, controles y hoja de ruta.

### 7. Puente técnico MISI-Ω → ONECLICK

El adaptador `ceunia/oneclick_gateway.py` conecta un contrato de intención MISI-Ω validado con el flujo de preparación de cotizaciones ya existente en `core/oneclick_flow.py`. No crea un segundo motor de pedidos.

- Requiere los permisos locales explícitos `read_catalog_snapshot` y `prepare_local_quote`.
- Reutiliza el catálogo con fuente, moneda, disponibilidad y vigencia verificables.
- Conserva la expresión original, objetivo e resultado esperado del contrato.
- Produce una propuesta local revisable; no envía pedidos, no reserva, no cobra ni invoca proveedores.
- Las pruebas específicas cubren preparación, permisos ausentes, contrato incompleto, conflicto entre intención y modalidad y límites de ejecución.

Comando reproducible:

```bash
python -m unittest discover -s tests -p 'test_oneclick_misi_bridge.py' -v
```

**Madurez:** integración local implementada en rama de propuesta; CI debe verificarse para el HEAD más reciente. No equivale a integración comercial ni operación productiva.

### 8. Estado y próximos hitos

Este archivo documenta el concepto y el alcance propuesto. El prototipo de interfaz permite abrir un pedido, escribirlo o dictarlo cuando el navegador admite reconocimiento de voz, y mostrar una respuesta demostrativa local. **No consulta proveedores, no confirma disponibilidad y no realiza compras ni reservas.**

La publicación web requiere que GitHub Pages esté habilitado para el repositorio y que el flujo de despliegue tenga permisos suficientes. La configuración automática de Pages no ha podido completarse con los permisos actuales de la integración.

Próximos hitos:

1. Habilitar GitHub Pages con origen GitHub Actions.
2. Publicar y verificar la demo mediante HTTPS.
3. Validar un piloto local con al menos un proveedor real autorizado.
4. Medir tasa de pedidos completados, tiempo, precio total, satisfacción y coste por operación.
5. Revisar marca, contratos, privacidad y propiedad intelectual con asesoramiento profesional antes de divulgar información confidencial o comprometer inversión.

### 8. Registro de autoría y límites de esta publicación

Esta versión se publica en el repositorio público de CEUNIA como registro fechado por el historial de commits de GitHub. Ese historial puede ayudar a documentar que este texto existía en una fecha determinada, pero por sí solo no prueba de manera concluyente la autoría original ni sustituye un registro legal, una búsqueda de anterioridades o asesoramiento jurídico.

**Declaración:** el concepto aquí descrito se presenta como propuesta de Néstor Matías de la Peña dentro de su línea de trabajo CEUNIA. Las funcionalidades, integraciones y resultados futuros quedan sujetos a desarrollo y validación.

---
*Documento de concepto. Versión 0.2.*
