# Piloto de extracción en dos pasos

Se probaron seis fragmentos conocidos de la revisión de cobertura. La evaluación es deliberadamente dirigida a casos problemáticos y no representa una muestra aleatoria del corpus. El flujo experimental no escribe en Memgraph ni modifica el archivo de progreso. La comparación usa los nodos del grafo anterior como referencia, no una ejecución nueva del extractor de un solo paso bajo condiciones idénticas.

Primero Haiku enumera afirmaciones; después estructura cada una conservando su identificador. Si una cita no coincide literalmente con su fragmento, se pide una corrección de citas una vez y se conserva el significado de la respuesta anterior. Si faltan identificadores, aparecen identificadores desconocidos o repetidos, o persiste una cita inválida, el resultado queda señalado como incompleto. Citas literales verificables no garantizan fidelidad semántica.

## Resultados observados

| Caso | Resultado |
| --- | --- |
| 3 — ciencia abierta | Recupera los tres asuntos esperados que antes solo estaban parcialmente recogidos. Añade una explicación sobre accesibilidad del conocimiento que no figura expresamente en el fragmento y debe revisarse. |
| 6 — contratación pública | Recupera la revisión de umbrales y las penalizaciones, pero la segunda fase reutiliza un identificador; el resultado se marca con error y no es apto para publicación. |
| 10 — zonas tensionadas | Recupera la declaración automática y la intervención subsidiaria. Las citas literales se verifican, incluida una cita del fragmento siguiente. |
| 21 — política de vivienda | Clasifica el cambio descrito en pasado como hecho realizado; además genera aspiraciones y diagnósticos. La clasificación es orientativa y necesita revisión humana. |
| 25 — violencia de género | Clasifica ambas afirmaciones como hechos realizados, pero una explicación atribuye incorrectamente a la UE el compromiso de crear centros y otra añade una interpretación no expresada en la cita. |
| 57 — Fiscalía | Recupera el sujeto y el verbo mediante contexto, pero clasifica la garantía como aspiración; la clasificación es discutible. |

Los seis casos produjeron 16 registros con citas que pasan la comprobación literal. En el caso 21 se hizo un reintento de cita. Hubo un error de identificador repetido en el caso 6. Las citas correctas no impidieron errores o añadidos en las explicaciones de los casos 3 y 25.

Después se incorporó un reintento limitado de estructura cuando la respuesta no se puede interpretar o no respeta los identificadores. Una repetición del caso 6 falló por una respuesta no interpretable antes de ese ajuste; una repetición posterior devolvió tres registros con citas válidas y sin errores de identificador, sin llegar a necesitar el nuevo reintento. Por tanto, la recuperación automática del error está probada con dobles de prueba, pero esa última respuesta real no demuestra su eficacia ante un nuevo fallo.

Se registraron 13 llamadas, 39.223 tokens de entrada y 8.878 de salida según los metadatos devueltos. Estos datos incluyen un reintento y no permiten calcular con precisión el coste total futuro; el flujo de dos pasos consume más llamadas que la extracción previa. Los resultados completos, incluido el uso por llamada, están en `cache/evaluacion-dos-pasos-20261127.json`.

## Decisión

No activar este flujo para regenerar todo el grafo. Antes hace falta resolver la salida con identificadores repetidos, reducir añadidos no sustentados en los resúmenes y evaluar la clasificación temporal y las omisiones con una muestra independiente más amplia. El comprobador actual detecta errores de citas e identificadores, pero no verifica automáticamente la verdad de la explicación ni el contenido que el primer paso dejó de identificar.
