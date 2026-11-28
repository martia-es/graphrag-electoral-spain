# GraphRAG Electoral 🗳️🕸️

Sistema de **GraphRAG (Retrieval-Augmented Generation con Grafos de Conocimiento y Vectores)** aplicado al análisis comparativo de programas electorales en formato PDF.

El proyecto combina dos capas en una única base de datos (**Memgraph 3.14**):
1. **Grafo Documental / Vectorial**: Fragmentación con Docling y LangChain, guardando vectores de 1024 dimensiones generados localmente con **`BAAI/bge-m3`** y enlaces secuenciales (`NEXT`).
2. **Grafo de Conocimiento Semántico**: Extracción con **Claude Haiku 5.5** de propuestas electorales concretas, temas clave y entidades, conectando partidos a través de conceptos comunes.

---

## 📐 Esquema del Grafo en Memgraph

```
     [Document] ──(:HAS_CHUNK)──► [Chunk] ──(:NEXT)──► [Chunk]
                                     ▲
                                     │ (:EXTRAIDA_DE)
                                     │
   [Partido] ──(:PROPONE)──► [Propuesta] ──(:SOBRE_TEMA)──► [Tema]
                                     │
                                     └──(:MENCIONA)────► [Entidad]
```

### Tipos de Nodos:
- `(:Document)`: Datos del archivo PDF original.
- `(:Chunk)`: Texto dividido del PDF + metadatos + **vector embedding** (`BAAI/bge-m3`, 1024 dims).
- `(:Partido)`: Formación política (`PP`, `PSOE`, `VOX`, `Sumar`, `Podemos`, `Frente Amplio`).
- `(:Propuesta)`: Medida política concreta extraída por el LLM.
- `(:Tema)`: Área temática normalizada (`Vivienda`, `Fiscalidad`, `Sanidad`, `Empleo`, `Pensiones`, etc.).
- `(:Entidad)`: Conceptos clave (`IRPF`, `Alquiler`, `SMI`, `Atención Primaria`, etc.).

---

## 🧠 Prompts y Modelos Pydantic (`src/prompts.py`)

Todos los prompts y modelos de extracción están centralizados en [src/prompts.py](file:///Users/marta/Proyectos/GraphRAG%20electoral/src/prompts.py).

El esquema y el prompt vigentes están en [src/prompts.py](src/prompts.py). Cada medida incluye una cita literal verificable y puede recoger acción, objetivo, destinatarios, instrumento, ámbito, plazo y cuantía cuando constan en el documento. El modelo de negocio, las reglas y las limitaciones están en [docs/modelo-grafo.md](docs/modelo-grafo.md).

---

## 🚀 Estructura del Proyecto

```text
├── docker-compose.yml       # Memgraph 3.14 (MAGE) + Memgraph Lab en Podman
├── docs/                    # Programas electorales en PDF
├── web/                     # Herramienta web estática (Tema, Comparar, Similitud, Puntos por partido)
├── pyproject.toml           # Dependencias del proyecto (uv)
├── .env                     # Variables de entorno (GROQ_API_KEY)
└── src/
    ├── main.py              # Ingesta, chunking con Docling, embeddings e indexación
    ├── memgraph_store.py    # Clase de abstracción de Memgraph (vectores + grafo)
    ├── prompts.py           # Prompts y esquemas Pydantic centralizados
    ├── extract_knowledge.py # Extracción semántica con Claude -> Nodos Tema/Propuesta y Choques
    ├── query_graphrag.py    # Motor de consultas analíticas y comparativas GraphRAG
    └── export_graph_html.py # Exportador de Memgraph a grafo interactivo HTML
```

---

## 🛠️ Cómo ejecutar el proyecto

### Generar o reanudar el grafo con progreso

Con Memgraph en marcha, las dependencias instaladas y `ANTHROPIC_API_KEY` configurada, ejecuta:

```bash
make grafo
```

El comando indexa los PDF de `docs/`, procesa los fragmentos con Claude y analiza relaciones candidatas. Muestra el porcentaje por documentos indexados, fragmentos extraídos y pares de relaciones intentados. La fase de relaciones examina **hasta 30 pares por tema**, por lo que no es exhaustiva; los resultados están pendientes de revisión humana. La primera fase puede tardar en procesar un documento antes de que aumente su porcentaje.

El progreso semántico se guarda en `cache/generacion-grafo-v3.progreso`. Si se interrumpe, vuelve a ejecutar `make grafo` para continuar; se volverá a indexar el material documental y se retomarán los fragmentos semánticos completados. Los fragmentos con errores quedan pendientes, y el comando sale con error si hay fallos. Las relaciones se vuelven a intentar al reanudar. El checkpoint identifica el texto principal, no detecta por sí solo cambios exclusivos en sus vecinos; usa otro archivo de estado si quieres reprocesar con contexto distinto.

Para omitir la ingesta cuando los documentos ya estén indexados:

```bash
make grafo-semantico
```

Puedes elegir otro checkpoint o modificar el límite de pares, por ejemplo: `make grafo ESTADO=cache/otra-ejecucion.progreso MAX_LOTES=10`. Usar un checkpoint nuevo sobre el mismo grafo puede repetir trabajo y generar duplicados. Estos comandos no vacían Memgraph ni aíslan una versión; la reindexación y la extracción actualizan o añaden datos sobre la base existente, y la identificación de duplicados requiere revisión. Las llamadas a Anthropic tienen coste.

### 1. Iniciar base de datos Memgraph y visualizador
```bash
podman compose up -d
```
- **Bolt (Base de datos)**: `bolt://localhost:7687`
- **Memgraph Lab (Web UI)**: [http://localhost:3000](http://localhost:3000)

### 2. Procesar PDFs e indexar vectores (Docling + Bge-M3)
```bash
python src/main.py
```

El proceso integral indexa los PDF y después ejecuta el mismo extractor semántico que el comando del paso 3, sin límite de fragmentos. No es necesario ejecutar ambos comandos consecutivamente. El resumen distingue fragmentos procesados, vacíos y fallidos; un fallo produce una salida de error. La cobertura corresponde a los fragmentos indexados, no garantiza que la conversión del PDF o el LLM hayan recuperado todas las medidas.

### 3. Extraer el Grafo de Conocimiento Semántico (Anthropic)
```bash
python src/extract_knowledge.py --limite 10  # piloto: primeros 10 fragmentos
python src/extract_knowledge.py             # todos los fragmentos; consume llamadas LLM
```

Configura `ANTHROPIC_API_KEY` en el entorno o en `.env`. Para reanudar la ejecución anterior sin repetir los fragmentos ya guardados: `python src/extract_knowledge.py --relaciones --estado cache/regeneracion-20261125.progreso`. Las nuevas propuestas registran el modelo utilizado; las anteriores se conservan. Este comando realiza llamadas de pago y no se inicia automáticamente al configurar la clave.

La extracción incorpora como contexto los fragmentos adyacentes verificables del mismo documento. La cita principal y las citas adicionales se validan por separado contra su fragmento de origen; sus identificadores se guardan. Solo los compromisos se guardan como `Propuesta`; hechos, aspiraciones, estudios, diagnósticos y casos inciertos se guardan como `Afirmacion`. Una clasificación del modelo no equivale a revisión humana. El archivo de progreso existente no reprocesa automáticamente los fragmentos que ya completó; repetir toda la extracción con un estado nuevo puede generar duplicados. `scripts/reconciliar_duplicados.py` genera candidatos conservadores sin fusionar nodos.

La extracción no borra la capa anterior. Al combinar versiones puede haber duplicados: la migración y limpieza requieren revisión. La misma cita, acción y fragmento producen el mismo identificador, pero una extracción modificada puede crear otra propuesta. Las citas no verificables se descartan. Cada llamada fallida al LLM se reintenta hasta tres veces; si persiste cualquier fallo se muestran los identificadores y el comando devuelve un error. Una ejecución completa puede suponer muchas llamadas y coste. El análisis opcional `--relaciones` es experimental: prioriza pares con conceptos y vocabulario compartidos, analiza hasta 30 pares por tema por defecto y deja las relaciones pendientes de revisión. No constituye un análisis exhaustivo. Puede ejecutarse aparte con `--solo-relaciones --tema Seguridad --max-lotes 10`.

### 4. Exportar la herramienta web estática
La UI es solo frontend: lee ficheros JSON de `web/data/`, sin API ni Memgraph en tiempo de uso. Genera los datos desde Memgraph cada vez que cambie el grafo:
```bash
make sitio    # python scripts/exportar_sitio_estatico.py
make web      # sirve web/ en http://localhost:8010
```


## 🚀 Estructura del Proyecto

```text
├── docker-compose.yml       # Memgraph 3.14 (MAGE) + Memgraph Lab en Podman
├── docs/                    # Programas electorales en PDF
├── web/                     # Herramienta web estática (Tema, Comparar, Similitud, Puntos por partido)
├── pyproject.toml           # Dependencias del proyecto (uv)
├── .env                     # Variables de entorno (GROQ_API_KEY)
└── src/
    ├── main.py              # Ingesta, chunking con Docling, embeddings e indexación
    ├── memgraph_store.py    # Clase de abstracción de Memgraph (vectores + grafo)
    ├── prompts.py           # Prompts y esquemas Pydantic centralizados
    ├── extract_knowledge.py # Extracción semántica con Claude -> Nodos Tema/Propuesta y Choques
    ├── query_graphrag.py    # Motor de consultas analíticas y comparativas GraphRAG
    └── export_graph_html.py # Exportador de Memgraph a grafo interactivo HTML
```

---

## 🛠️ Cómo ejecutar el proyecto

### Generar o reanudar el grafo con progreso

Con Memgraph en marcha, las dependencias instaladas y `ANTHROPIC_API_KEY` configurada, ejecuta:

```bash
make grafo
```

El comando indexa los PDF de `docs/`, procesa los fragmentos con Claude y analiza relaciones candidatas. Muestra el porcentaje por documentos indexados, fragmentos extraídos y pares de relaciones intentados. La fase de relaciones examina **hasta 30 pares por tema**, por lo que no es exhaustiva; los resultados están pendientes de revisión humana. La primera fase puede tardar en procesar un documento antes de que aumente su porcentaje.

El progreso semántico se guarda en `cache/generacion-grafo-v3.progreso`. Si se interrumpe, vuelve a ejecutar `make grafo` para continuar; se volverá a indexar el material documental y se retomarán los fragmentos semánticos completados. Los fragmentos con errores quedan pendientes, y el comando sale con error si hay fallos. Las relaciones se vuelven a intentar al reanudar. El checkpoint identifica el texto principal, no detecta por sí solo cambios exclusivos en sus vecinos; usa otro archivo de estado si quieres reprocesar con contexto distinto.

Para omitir la ingesta cuando los documentos ya estén indexados:

```bash
make grafo-semantico
```

Puedes elegir otro checkpoint o modificar el límite de pares, por ejemplo: `make grafo ESTADO=cache/otra-ejecucion.progreso MAX_LOTES=10`. Usar un checkpoint nuevo sobre el mismo grafo puede repetir trabajo y generar duplicados. Estos comandos no vacían Memgraph ni aíslan una versión; la reindexación y la extracción actualizan o añaden datos sobre la base existente, y la identificación de duplicados requiere revisión. Las llamadas a Anthropic tienen coste.

### 1. Iniciar base de datos Memgraph y visualizador
```bash
podman compose up -d
```
- **Bolt (Base de datos)**: `bolt://localhost:7687`
- **Memgraph Lab (Web UI)**: [http://localhost:3000](http://localhost:3000)

### 2. Procesar PDFs e indexar vectores (Docling + Bge-M3)
```bash
python src/main.py
```

El proceso integral indexa los PDF y después ejecuta el mismo extractor semántico que el comando del paso 3, sin límite de fragmentos. No es necesario ejecutar ambos comandos consecutivamente. El resumen distingue fragmentos procesados, vacíos y fallidos; un fallo produce una salida de error. La cobertura corresponde a los fragmentos indexados, no garantiza que la conversión del PDF o el LLM hayan recuperado todas las medidas.

### 3. Extraer el Grafo de Conocimiento Semántico (Anthropic)
```bash
python src/extract_knowledge.py --limite 10  # piloto: primeros 10 fragmentos
python src/extract_knowledge.py             # todos los fragmentos; consume llamadas LLM
```

Configura `ANTHROPIC_API_KEY` en el entorno o en `.env`. Para reanudar la ejecución anterior sin repetir los fragmentos ya guardados: `python src/extract_knowledge.py --relaciones --estado cache/regeneracion-20261125.progreso`. Las nuevas propuestas registran el modelo utilizado; las anteriores se conservan. Este comando realiza llamadas de pago y no se inicia automáticamente al configurar la clave.

La extracción incorpora como contexto los fragmentos adyacentes verificables del mismo documento. La cita principal y las citas adicionales se validan por separado contra su fragmento de origen; sus identificadores se guardan. Solo los compromisos se guardan como `Propuesta`; hechos, aspiraciones, estudios, diagnósticos y casos inciertos se guardan como `Afirmacion`. Una clasificación del modelo no equivale a revisión humana. El archivo de progreso existente no reprocesa automáticamente los fragmentos que ya completó; repetir toda la extracción con un estado nuevo puede generar duplicados. `scripts/reconciliar_duplicados.py` genera candidatos conservadores sin fusionar nodos.

La extracción no borra la capa anterior. Al combinar versiones puede haber duplicados: la migración y limpieza requieren revisión. La misma cita, acción y fragmento producen el mismo identificador, pero una extracción modificada puede crear otra propuesta. Las citas no verificables se descartan. Cada llamada fallida al LLM se reintenta hasta tres veces; si persiste cualquier fallo se muestran los identificadores y el comando devuelve un error. Una ejecución completa puede suponer muchas llamadas y coste. El análisis opcional `--relaciones` es experimental: prioriza pares con conceptos y vocabulario compartidos, analiza hasta 30 pares por tema por defecto y deja las relaciones pendientes de revisión. No constituye un análisis exhaustivo. Puede ejecutarse aparte con `--solo-relaciones --tema Seguridad --max-lotes 10`.

### 4. Generar y Visualizar el Grafo Interactivo en HTML
Exporta directamente todo el conocimiento de Memgraph a un archivo HTML autónomo (`grafo.html`) con física interactiva en Canvas 2D, filtros de partidos/temas, aristas de conflicto/acuerdo, zoom, buscador y panel lateral:
```bash
python src/export_graph_html.py
open grafo.html
```

### 5. Consultas y Comparativas con GraphRAG
Ejecuta preguntas analíticas que cruzan propuestas, consensos y discrepancias entre partidos:
```bash
python src/query_graphrag.py "Compara las propuestas de vivienda entre PP, Sumar y Podemos"
python src/query_graphrag.py "¿Qué medidas proponen en Sanidad y Salud Mental?"
```

---

### 6. UI web estática (Tema, Comparar, Similitud, Puntos por partido)

```bash
make sitio && make web
# abrir http://localhost:8010
```

Frontend sin dependencias propias en [web/](web/), sin backend. `make sitio` ejecuta [scripts/exportar_sitio_estatico.py](scripts/exportar_sitio_estatico.py): genera `web/data/` (JSON, la ficha de cada propuesta agrupada en 256 ficheros), localiza la página de cada cita con [scripts/indexar_paginas.py](scripts/indexar_paginas.py) y copia los PDF a `web/docs/`. Ambos directorios se versionan para poder publicar el sitio tal cual.

- **Tema:** visión global de una temática con [Cytoscape.js](https://js.cytoscape.org/) (zoom con rueda, desplazamiento, nodos arrastrables, resaltado del vecindario, tooltips, buscador y filtro por partido): grafo de conceptos por partido o de relaciones entre propuestas, con control de cuántos nodos mostrar.
- **Comparar:** dos partidos tema a tema: conceptos comunes y exclusivos, coincidencias y oposiciones.
- **Similitud:** TF-IDF sobre palabras y conceptos, similitud coseno, mapa MDS y desglose por temática con los términos que explican el parecido.
- **Puntos por partido:** todas las propuestas, una a una, con "Ver en el programa": abre el PDF original en un panel lateral (PDF.js) en la página de la cita y con el párrafo subrayado.

Las relaciones entre partidos son automáticas y sin revisión humana; hay pocas oposiciones detectadas. El puerto 8000 lo ocupa `gvproxy` (podman) en esta máquina.

#### Publicar en GitHub Pages

`web/` es un sitio estático autocontenido (rutas relativas, navegación por `#`), sin servidor ni base de datos. El workflow [.github/workflows/pages.yml](.github/workflows/pages.yml) lo publica al hacer push a `develop`:

1. En GitHub: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. Si cambia el grafo: `make sitio`, commit de `web/` y push.
3. El sitio queda en `https://<usuario>.github.io/<repositorio>/`.

Peso aproximado: 50 MB de datos y 45 MB de PDF (límite de Pages: 1 GB). Los PDF son los programas de los partidos: comprueba que puedes redistribuirlos antes de publicar, o retira `web/docs/` (el visor lateral dejará de funcionar, el resto no). El grafo (Cytoscape.js) y el visor (PDF.js) se cargan desde cdnjs, así que la web necesita conexión.

## 📊 Visualización en Memgraph Lab

Abre **[http://localhost:3000](http://localhost:3000)** y navega a **Query Execution**.

### Consultas Cypher útiles:

#### 1. Ver qué propone cada partido sobre Vivienda:
```cypher
MATCH (t:Tema {nombre: 'Vivienda'})<-[r2:SOBRE_TEMA]-(pr:Propuesta)<-[r1:PROPONE]-(p:Partido)
RETURN t, r2, pr, r1, p;
```

#### 2. Ver todas las propuestas y temas conectados:
```cypher
MATCH (p:Partido)-[r1:PROPONE]->(pr:Propuesta)-[r2:SOBRE_TEMA]->(t:Tema)
RETURN p, r1, pr, r2, t;
```

#### 3. Búsqueda semántica vectorial combinada con Grafo:
```cypher
CALL vector_search.search('chunk_index', 3, $query_vector)
YIELD node, similarity
OPTIONAL MATCH (pr:Propuesta)-[:EXTRAIDA_DE]->(node)
OPTIONAL MATCH (pr)-[:SOBRE_TEMA]->(t:Tema)
RETURN node.partido, node.text, pr.texto, t.nombre, similarity;
```

### Estilo visual recomendado (Pestaña "Graph Style editor"):
```javascript
@NodeStyle HasLabel(node, "Tema") {
  color: #10b981
  size: 14
  label: Property(node, "nombre")
}

@NodeStyle HasLabel(node, "Partido") {
  color: #3b82f6
  size: 16
  label: Property(node, "nombre")
}

@NodeStyle HasLabel(node, "Propuesta") {
  color: #f59e0b
  size: 8
  label: Property(node, "texto")
}

@NodeStyle HasLabel(node, "Entidad") {
  color: #8b5cf6
  size: 7
  label: Property(node, "nombre")
}
```
