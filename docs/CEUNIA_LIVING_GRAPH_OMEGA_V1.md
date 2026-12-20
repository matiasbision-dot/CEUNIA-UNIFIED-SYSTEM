# CEUNIA Living Graph Ω — Arquitectura y MVP v1.0

**Estado:** especificación + prototipo web local-first en esta rama.  
**Madurez:** prototipo local; no es todavía un grafo histórico completo, un backend multiusuario ni una integración productiva.  
**Propósito:** convertir el conocimiento, las investigaciones, los experimentos, los proyectos y las oportunidades de CEUNIA en un sistema relacional explorable, trazable y capaz de proponer nuevas integraciones.

## 1. Decisión arquitectónica

Living Graph Ω será la capa relacional del ecosistema CEUNIA. No reemplaza Memoria Viva, CER, Prospectador, Market Radar, INTER-IA ni los repositorios fuente. Los conecta mediante referencias, relaciones tipadas y eventos auditables.

Principio rector: **un universo lógico, múltiples subgrafos interoperables**. Cada dominio conserva su contexto y sus reglas; las relaciones entre dominios permiten generar subgrafos emergentes sin fusionar indiscriminadamente sus datos.

El MVP usa una aplicación web estática y un inventario local embebido. Incluye los 110 documentos indexados del repositorio canónico, nodos conceptuales iniciales y almacenamiento local del navegador. El usuario puede añadir nodos, explorar relaciones, generar propuestas de conexión, aceptar o descartar propuestas e importar/exportar JSON. No transmite datos ni ejecuta acciones externas.

## 2. Dominios iniciales

| Dominio | Contenido |
|---|---|
| Ideas y conocimiento | Conceptos, definiciones, hipótesis, vocabulario y preguntas |
| Matemática y ciencia | Fibonacci/Lucas, primos, φ, π, geometría, tiempo, mediciones |
| Conciencia y evolución | Metaobservación, Punto Albedrío, memoria, coevolución |
| Tecnología y arquitectura | IA, modelos, agentes, APIs, INTER-IA, algoritmos |
| Proyectos y experimentos | Repositorios, prototipos, resultados, métricas, aprendizajes |
| Empresas y oportunidades | Organizaciones, capacidades, necesidades, alianzas y pilotos |
| Evidencia y gobernanza | Fuentes, afirmaciones, CER, decisiones, autorizaciones |

Los dominios son etiquetas de clasificación, no compartimentos estancos.

## 3. Modelo de grafo

### 3.1 Nodo

Cada nodo representa una entidad identificable. Campos mínimos:

- \`id\`: identificador estable, no derivado del título.
- \`type\`: idea, research, experiment, project, technology, company, opportunity, evidence, decision o capability.
- \`domain\`: dominio principal.
- \`title\`, \`summary\`: nombre y descripción breve.
- \`tags\`: conceptos normalizados para comparación.
- \`status\`: proposed, candidate, validated, implemented, archived o disputed.
- \`evidence_level\`: unknown, anecdotal, documented, reproducible, independently_verified.
- \`source_refs\`: rutas, URLs, commits, documentos o IDs de evidencia.
- \`created_at\`, \`updated_at\`, \`version\`: trazabilidad temporal.
- \`valuation\`: vector multidimensional, nunca una verdad o precio único.

### 3.2 Arista

Una arista expresa una relación explícita y tipada:

- \`related_to\`, \`supports\`, \`contradicts\`, \`derived_from\`
- \`uses\`, \`implements\`, \`depends_on\`, \`integrates_with\`
- \`complements\`, \`tests\`, \`measures\`, \`creates_opportunity\`
- \`belongs_to\`, \`supersedes\`, \`evidenced_by\`

Campos: \`id\`, \`source\`, \`target\`, \`type\`, \`weight\` (0–1), \`confidence\` (0–1), \`rationale\`, \`evidence_refs\`, \`created_at\`, \`created_by\`, \`status\`.

Una similitud semántica no crea automáticamente una relación factual. Las conexiones propuestas permanecen como candidatas hasta aceptación o verificación.

### 3.3 Subgrafo

Un subgrafo es una vista o selección reproducible de nodos y aristas. Puede representar una investigación, proyecto, problema, oportunidad o integración. Debe conservar las referencias a sus nodos originales y registrar los criterios de selección.

## 4. Valorización multidimensional

La idea original de tokenización se implementa primero como **unidades internas de valor informacional**, no como criptoactivo, título, precio ni promesa financiera.

Cada nodo puede tener un vector de 0 a 1:

- afinidad: similitud con el contexto consultado;
- complementariedad: capacidad de aportar una pieza faltante;
- novedad: carácter no redundante de la conexión;
- evidencia: solidez y verificabilidad de sus fuentes;
- viabilidad: posibilidad de realizar una prueba concreta;
- impacto potencial: alcance plausible si la hipótesis funciona;
- madurez: grado de desarrollo demostrado.

La interfaz puede mostrar un índice orientativo de oportunidad:
\`0.20 × afinidad + 0.20 × complementariedad + 0.15 × novedad + 0.20 × evidencia + 0.10 × viabilidad + 0.10 × impacto + 0.05 × madurez\`.

Los pesos son provisionales y versionados. El índice no es probabilidad de éxito, valor económico, valoración de empresa ni evaluación de verdad. Los componentes individuales siempre deben poder inspeccionarse. La falta de evidencia no puede compensarse con popularidad o conectividad.

## 5. Motor de afinidad y generación de propuestas

### 5.1 MVP determinista

El prototipo calcula una similitud de etiquetas mediante Jaccard:

\`J(A,B) = |A ∩ B| / |A ∪ B|\`

A ello añade señales explícitas y transparentes:
- bonificación acotada por dominios diferentes;
- coincidencia de tipo de problema o capacidad, cuando esté declarada;
- penalización por duplicación de etiquetas/títulos;
- exclusión de pares ya conectados;
- bloqueo de nodos archivados o disputados cuando la propuesta requiera evidencia firme.

La fórmula del MVP solo ordena candidatos para inspección. No infiere causalidad ni descubre hechos automáticamente.

### 5.2 Propuestas recursivas

Una propuesta aceptada puede formar un subgrafo y originar una nueva pregunta, hipótesis o proyecto. El motor nunca crea una cadena infinita de nodos autónomos: cada iteración tiene límites, presupuesto, profundidad máxima y revisión.

Secuencia:
1. incorporar nodo o evidencia;
2. normalizar conceptos;
3. calcular candidatos;
4. explicar por qué cada relación es sugerida;
5. presentar propuesta al usuario;
6. aceptar, editar o descartar;
7. registrar evento y versión;
8. volver a explorar solo dentro del alcance definido.

## 6. Interacción y experiencia

El MVP incluye:
- visualización de nodos y relaciones en SVG;
- filtros por dominio, estado y texto;
- panel de detalle de nodo y sus conexiones;
- formulario para añadir nodos;
- generación de propuestas de conexión;
- aceptación explícita o descarte de cada propuesta;
- exportación JSON del grafo;
- importación JSON con validación de estructura y referencias;
- persistencia local mediante \`localStorage\`;
- reinicio de los datos de demostración.

La visualización organiza los nodos en clústeres por dominio. Los nodos documentales preservan título, sección y ruta del índice; no implican que el contenido de cada documento haya sido extraído ni sintetizado. La aplicación permite exportar subgrafos de un nodo y sus vecinos o de un dominio completo. El JSON exportado es el formato portable del MVP.

## 7. Integración con CEUNIA

| Sistema | Relación con Living Graph |
|---|---|
| Memoria Viva / Ω12 / Ω13 | Referencias a eventos, bundles y continuidad; no duplicar su ledger |
| CER | Registrar altas, cambios, propuestas aceptadas/descartadas e importaciones |
| ARAP | Proporcionar contexto y recuperar relaciones relevantes |
| Punto Albedrío | Revisar cambios canónicos, integraciones y acciones externas; consultivo |
| Prospectador / Market Radar Ω | Convertir empresas, señales y oportunidades en nodos con evidencia |
| INTER-IA | Conectar capacidades y adaptadores declarados y verificados |
| Evolution Audit / VES | Medir cobertura, calidad de evidencia, evolución y resultados |

La integración real con estos sistemas es una fase posterior. En el MVP se conservan referencias y formatos exportables, sin afirmar conectores activos.

## 8. Gobernanza y seguridad

- Lectura y exploración local por defecto.
- No cargar secretos, credenciales, datos personales sensibles ni datos de clientes en el MVP.
- No enviar datos a servicios externos.
- Importaciones se validan antes de reemplazar el estado actual.
- Las propuestas se distinguen visualmente de las relaciones aceptadas.
- Las hipótesis, resultados negativos, contradicciones y estados desconocidos se conservan.
- Las acciones externas, publicación de datos, cambios de políticas y compromisos comerciales requieren autorización específica.
- Punto Albedrío recomienda revisar; no concede permisos.
- Cada dato debe tener procedencia o declararse explícitamente sin fuente.
- La exportación puede contener todo el contenido local: el usuario debe revisarla antes de compartirla.

## 9. Eventos y trazabilidad

Eventos mínimos a registrar en la futura integración CER:
- \`graph.initialized\`
- \`node.created\`, \`node.updated\`, \`node.archived\`
- \`edge.proposed\`, \`edge.accepted\`, \`edge.rejected\`
- \`subgraph.created\`
- \`graph.imported\`, \`graph.exported\`
- \`valuation.calculated\`
- \`evidence.attached\`

Cada evento deberá incluir ID, fecha, actor, objeto, versión, resultado y referencias. El MVP conserva cambios en el estado local y permite exportar el grafo; todavía no implementa un ledger CER durable ni firmado.

## 10. Contrato JSON de referencia

\`\`\`json
{
  "schema_version": "ceunia.living-graph.v1",
  "graph_id": "ceunia-main",
  "title": "CEUNIA Living Graph Ω",
  "updated_at": "ISO-8601",
  "nodes": [{
    "id": "node-id",
    "type": "research",
    "domain": "mathematics",
    "title": "Título",
    "summary": "Descripción",
    "tags": ["tag-a", "tag-b"],
    "status": "candidate",
    "evidence_level": "documented",
    "source_refs": [],
    "valuation": {
      "affinity": 0.0,
      "complementarity": 0.0,
      "novelty": 0.0,
      "evidence": 0.0,
      "feasibility": 0.0,
      "impact": 0.0,
      "maturity": 0.0
    }
  }],
  "edges": [{
    "id": "edge-id",
    "source": "node-id",
    "target": "other-node-id",
    "type": "related_to",
    "weight": 0.5,
    "confidence": 0.5,
    "rationale": "Motivo explícito",
    "evidence_refs": [],
    "status": "accepted"
  }]
}
\`\`\`

Este contrato es orientativo. El importador debe validar versión, IDs únicos, referencias existentes, tipos permitidos y rangos numéricos antes de aceptar un archivo.

## 11. Pruebas y criterios de aceptación del MVP

1. La aplicación abre sin servidor ni dependencias externas.
2. Los datos de demostración incluyen los dominios principales de CEUNIA.
3. Se puede seleccionar un nodo y consultar sus relaciones.
4. Los filtros no alteran ni eliminan datos.
5. Una propuesta nueva no se convierte en arista aceptada hasta la acción explícita del usuario.
6. La fórmula de afinidad es determinista y muestra su explicación.
7. Exportar e importar conserva nodos y aristas válidos.
8. Importaciones inválidas se rechazan sin destruir el estado actual.
9. No se realizan solicitudes de red ni se exponen credenciales.
10. Se puede restaurar el conjunto de demostración.

## 12. Hoja de ruta

- **P0 — prototipo local:** grafo de demostración, edición local, filtros, propuestas, import/export y documentación.
- **P1 — inventario histórico:** importar artefactos seleccionados de CEUNIA, extraer metadatos, deduplicar y enlazar commits, experimentos y documentos con procedencia.
- **P2 — motor semántico:** embeddings opcionales, extracción asistida, búsqueda híbrida y detección de contradicciones, siempre con evidencia y revisión.
- **P3 — integración CER/Memoria Viva:** eventos durables, snapshots, versionado, hash y restauración.
- **P4 — federación de grafos:** subgrafos por proyecto/repositorio/organización, permisos, sincronización y resolución de conflictos.
- **P5 — oportunidad e integración empresarial:** Market Radar, Prospectador y capacidades INTER-IA con fuentes verificadas y PA.

## 13. Despliegue y madurez

El workflow Pages publica esta aplicación en \`/living-graph/\` cuando los cambios llegan a \`main\`. Un workflow exitoso confirma ensamblado y publicación del sitio estático, no sincronización histórica ni backend.

**Estado de esta entrega:** especificación y prototipo integrados en `main`. El despliegue estático público fue completado por GitHub Pages en https://matiasbision-dot.github.io/CEUNIA-UNIFIED-SYSTEM/living-graph/ (workflow `Deploy CEUNIA web apps to GitHub Pages`, ejecución exitosa sobre el commit de integración `c2febdc24e7518f96d7d7b2daa5d8e150af55fdf`). El inventario inicial cubre los 110 documentos enlazados en `docs/INDEX.md`. La extracción semántica de su contenido, la incorporación de material histórico no indexado y la reconciliación con otros repositorios quedan como fases siguientes.

## 14. Decisiones pendientes para fases posteriores

- motor de grafo persistente (SQLite/relacional con tablas de aristas frente a base nativa de grafos);
- política de identidad y permisos por subgrafo;
- esquema de procedencia unificado para repositorios externos;
- estrategia de embeddings y proveedores;
- retención, borrado, sincronización y resolución de conflictos;
- evaluación independiente de la utilidad de los rankings.

La decisión inicial es mantener el MVP independiente de proveedor y de infraestructura remota, priorizando portabilidad, claridad y reversibilidad.
