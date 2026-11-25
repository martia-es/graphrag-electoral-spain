# Modelo de negocio del grafo electoral

## Preguntas que debe responder

Qué medidas concretas propone cada partido, a quién afectan, con qué instrumentos y condiciones, dónde está la evidencia en el programa y qué medidas de otros partidos son comparables. La ausencia de una propuesta en el grafo no demuestra que no exista en el programa: depende de la cobertura y de la calidad de extracción.

## Entidades y relaciones

- **Documento**: una edición concreta de un programa y su procedencia. Contiene fragmentos ordenados (`HAS_CHUNK`, `NEXT`).
- **Fragmento**: unidad de procesamiento y evidencia; conserva texto, partido, fuente, sección y posición disponibles. Las páginas solo pueden citarse si se incorporan como metadato fiable en la ingesta.
- **Partido**: autor atribuido al documento. `PROPONE` vincula partido y propuesta.
- **Propuesta**: una medida explícita y atómica. Conserva resumen, acción, objetivo, destinatarios, instrumento, ámbito territorial, plazo y cuantía; los campos desconocidos quedan vacíos. La cita literal se comprueba contra el fragmento enlazado por `EXTRAIDA_DE`. La cita verificable no garantiza por sí sola que la interpretación del modelo sea correcta.
- **Tema**: clasificación general de la medida (`SOBRE_TEMA`), con `Otros` para evitar forzar categorías. No es una propuesta ni una entidad específica.
- **Entidad**: concepto concreto mencionado en una propuesta (`MENCIONA`), como IRPF o atención primaria. Compartir una entidad permite localizar medidas potencialmente comparables; no demuestra acuerdo ni contradicción.
- **Relación entre propuestas**: `COINCIDE_CON` u `OPUESTA_A` son hipótesis de comparación justificadas, no hechos equivalentes a un pacto. El análisis nuevo identifica su origen LLM y estado pendiente de revisión. Las relaciones antiguas pueden carecer de esos metadatos.

## Reglas operativas y calidad

La extracción procesa fragmentos no vacíos en orden estable, sin excluir por palabra clave, posición o longitud. No obstante, fragmentación, tablas, índices, texto dividido o errores OCR pueden reducir la calidad. Cada propuesta debe apoyarse en una cita continua del propio fragmento; se aceptan diferencias de espacios, no paráfrasis. Se descartan candidatas sin cita verificable o sin acción. El texto del documento se trata como evidencia, no como instrucciones.

Los campos opcionales se extraen solo cuando son explícitos. Se preservan negaciones, cifras y condiciones en la cita; el resumen y demás campos necesitan validación humana. Los identificadores derivan del partido, fragmento, cita y acción: una repetición idéntica reutiliza el nodo, pero un cambio de formulación puede generar duplicados. Un mismo compromiso repetido en varios fragmentos también puede generar nodos distintos. Es necesario diseñar reconciliación y revisión antes de unirlos automáticamente.

El texto de la propuesta y el motivo de una relación se redactan en lenguaje cotidiano, manteniendo condiciones y cifras relevantes y sin presentar compromisos como hechos. La cita conserva literalmente las palabras del documento. La claridad y la fidelidad dependen del modelo y deben comprobarse sobre una muestra; los textos antiguos no se actualizan por cambiar el prompt.

La extracción no elimina ni sustituye el grafo anterior. Los datos antiguos no adquieren automáticamente citas ni campos nuevos. Antes de migrar, conviene crear una copia de la base, ejecutar un piloto aislado, medir precisión, cobertura y duplicados contra una muestra anotada, y acordar un mecanismo de publicación y reversión. No borrar la capa anterior hasta validar una migración.

El análisis opcional de relaciones es experimental: considera hasta 15 propuestas por tema y solo acepta identificadores presentes en el lote y de partidos distintos. Puede omitir relaciones, equivocarse o coexistir con relaciones antiguas; necesita revisión humana y no debe presentarse como un inventario completo. El número de aristas tampoco representa el número de propuestas afectadas.

## Evolución recomendada

1. Incorporar edición, fecha y localizadores de página fiables y registrar versión de prompt/modelo y ejecución para auditar cada extracción.
2. Evaluar extracción y comparaciones con ejemplos anotados por tema y partido; medir cobertura, fidelidad de citas, precisión y falsos acuerdos/oposiciones.
3. Incorporar ejecución reanudable por fragmento, gestión explícita de fallos, reconciliación entre fragmentos y publicación de versiones sin mezclar ejecuciones.
4. Comparar por asunto concreto y lotes completos, guardar evidencias de ambos extremos y ofrecer revisión y estados visibles para cada relación.
5. Exponer filtros y detalle por tipo de nodo, fuente y estado de revisión; indicar claramente cualquier límite de visualización.
