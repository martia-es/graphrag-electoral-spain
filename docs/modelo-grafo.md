# Modelo de negocio del grafo electoral

## Preguntas que debe responder

Qué medidas concretas propone cada partido, a quién afectan, con qué instrumentos y condiciones, dónde está la evidencia en el programa y qué medidas de otros partidos son comparables. La ausencia de una propuesta en el grafo no demuestra que no exista en el programa: depende de la cobertura y de la calidad de extracción.

## Entidades y relaciones

- **Documento**: una edición concreta de un programa y su procedencia. Contiene fragmentos ordenados (`HAS_CHUNK`, `NEXT`).
- **Fragmento**: unidad de procesamiento y evidencia; conserva texto, partido, fuente, sección y posición disponibles. Las páginas solo pueden citarse si se incorporan como metadato fiable en la ingesta.
- **Partido**: autor atribuido al documento. `PROPONE` vincula partido y propuesta.
- **Propuesta**: una medida explícita y atómica clasificada como compromiso futuro. Conserva resumen, acción, objetivo, destinatarios, instrumento, ámbito territorial, plazo y cuantía; los campos desconocidos quedan vacíos. La cita literal principal se comprueba contra el fragmento enlazado por `EXTRAIDA_DE`. Citas adicionales continuas se validan en sus fragmentos adyacentes y se enlazan con `CITA_CONTEXTO`. Una cita verificable no garantiza por sí sola que la interpretación del modelo sea correcta.
- **Afirmación**: aspiración, hecho realizado, diagnóstico, estudio o caso incierto. Las nuevas extracciones las guardan como `Afirmacion` y `EXPRESA`, no como propuestas. La clasificación del modelo puede equivocarse y necesita revisión. Los nodos anteriores no se reclasifican automáticamente.
- **Tema**: clasificación general de la medida (`SOBRE_TEMA`), con `Otros` para evitar forzar categorías. No es una propuesta ni una entidad específica.
- **Entidad**: concepto concreto mencionado en una propuesta (`MENCIONA`), como IRPF o atención primaria. Compartir una entidad permite localizar medidas potencialmente comparables; no demuestra acuerdo ni contradicción.
- **Relación entre propuestas**: `COINCIDE_CON` u `OPUESTA_A` son hipótesis de comparación justificadas, no hechos equivalentes a un pacto. El análisis nuevo identifica su origen LLM y estado pendiente de revisión. Las relaciones antiguas pueden carecer de esos metadatos.

## Reglas operativas y calidad

La extracción procesa fragmentos no vacíos en orden estable, sin excluir por palabra clave, posición o longitud. También envía como contexto el anterior y el siguiente si están enlazados por `NEXT`, son consecutivos y pertenecen al mismo documento y partido; ante vecinos ambiguos se omite ese contexto. El modelo solo debe extraer afirmaciones con evidencia en el fragmento principal. Cada cita se comprueba por separado contra el texto del fragmento que identifica, admitiendo diferencias de espacios, no paráfrasis ni citas compuestas. Los IDs de los vecinos usados se guardan como metadatos. Si alguna cita es inválida, la candidata se rechaza y el fragmento queda pendiente de reintento; otras candidatas válidas del mismo fragmento pueden haberse guardado ya. La ventana ayuda con referencias y cortes, pero no garantiza recuperar todas las medidas y el solapamiento puede producir duplicados. El texto del documento se trata como evidencia, no como instrucciones.

El informe `docs/candidatos-reconciliacion.md` agrupa candidatos del mismo partido con texto idéntico, o con cita y acción idénticas, tras normalizar espacios y mayúsculas. Los grupos pueden solaparse y solo son una señal para revisión: no se fusionan nodos ni se alteran relaciones. El método no detecta todas las paráfrasis ni demuestra por sí solo equivalencia de alcance, condiciones o destinatarios.

El archivo de progreso anterior identifica fragmentos ya procesados y se conserva; reanudarlo no vuelve a procesar esos fragmentos con contexto. Una revisión o reprocesado deliberado necesita otro archivo de estado y una estrategia de reconciliación para no mezclar ni duplicar resultados.

Los campos opcionales se extraen solo cuando son explícitos. Se preservan negaciones, cifras y condiciones en la cita; el resumen y demás campos necesitan validación humana. Los identificadores derivan del partido, fragmento, cita y acción: una repetición idéntica reutiliza el nodo, pero un cambio de formulación puede generar duplicados. Un mismo compromiso repetido en varios fragmentos también puede generar nodos distintos. Es necesario diseñar reconciliación y revisión antes de unirlos automáticamente.

El texto de la propuesta y el motivo de una relación se redactan en lenguaje cotidiano, manteniendo condiciones y cifras relevantes y sin presentar compromisos como hechos. La cita conserva literalmente las palabras del documento. La claridad y la fidelidad dependen del modelo y deben comprobarse sobre una muestra; los textos antiguos no se actualizan por cambiar el prompt.

La extracción no elimina ni sustituye el grafo anterior. Los datos antiguos no adquieren automáticamente citas ni campos nuevos. Antes de migrar, conviene crear una copia de la base, ejecutar un piloto aislado, medir precisión, cobertura y duplicados contra una muestra anotada, y acordar un mecanismo de publicación y reversión. No borrar la capa anterior hasta validar una migración.

El análisis opcional de relaciones es experimental: selecciona pares de partidos distintos que comparten una entidad y vocabulario, y limita el número de pares examinados por tema. Solo acepta identificadores presentes en el par. Puede omitir relaciones entre medidas que usan vocabulario diferente, equivocarse o coexistir con relaciones antiguas; necesita revisión humana y no debe presentarse como un inventario completo. El número de aristas tampoco representa el número de propuestas afectadas. Algunas extracciones pueden describir acciones ya realizadas; deben revisarse antes de interpretar una relación como una comparación de compromisos.

## Evolución recomendada

1. Incorporar edición, fecha y localizadores de página fiables y registrar versión de prompt/modelo y ejecución para auditar cada extracción.
2. Evaluar extracción y comparaciones con ejemplos anotados por tema y partido; medir cobertura, fidelidad de citas, precisión y falsos acuerdos/oposiciones.
3. Incorporar ejecución reanudable por fragmento, gestión explícita de fallos, reconciliación entre fragmentos y publicación de versiones sin mezclar ejecuciones.
4. Comparar por asunto concreto y lotes completos, guardar evidencias de ambos extremos y ofrecer revisión y estados visibles para cada relación.
5. Exponer filtros y detalle por tipo de nodo, fuente y estado de revisión; indicar claramente cualquier límite de visualización.
