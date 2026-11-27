# Revisión de cobertura de fragmentos — 27 de noviembre de 2026

## Método y límites

Revisión realizada por el asistente sobre fragmentos indexados en Memgraph, sus propuestas enlazadas y, en los casos pertinentes, los fragmentos vecinos y sus propuestas. No es una validación humana independiente ni una revisión completa de los PDF.

Se seleccionaron por hash reproducible cinco fragmentos con propuestas y cinco sin propuestas por partido: 60 en total, 30 de cada clase. La muestra fuerza el equilibrio entre clases y partidos, por lo que sus porcentajes no representan directamente la distribución del corpus. La búsqueda de medidas ausentes se limita al fragmento y a sus vecinos; una medida podría aparecer en otra parte del grafo.

En el conjunto hay 4148 fragmentos no vacíos: 2.982 con al menos un nodo de propuesta enlazado y 1.166 sin ninguno. Un fragmento sin nodos puede ser un índice, título, diagnóstico o continuación y no implica por sí mismo una omisión.

## Resultado

- En 7 de los 60 fragmentos revisados se observaron medidas concretas que no se encontraron en el fragmento ni en los vecinos examinados: tres del grupo sin nodos y cuatro del grupo con nodos. Algunos casos son medidas divididas entre fragmentos. Son candidatos a omisión, no demostración de ausencia en todo el grafo.
- En seis fragmentos se observaron posibles falsos positivos o problemas de fidelidad: un estudio convertido en medida, hechos ya realizados y objetivos generales guardados como compromisos. Son observaciones independientes de las omisiones.
- Un fragmento contiene un posible solapamiento entre un nodo amplio y otro más específico. No se ha fusionado ninguno.
- Los demás fragmentos no presentan una omisión clara en esta revisión limitada; esto no demuestra que su extracción sea exhaustiva.

## Qué corregir

1. Procesar con una ventana de contexto que incluya fragmentos vecinos y mantener localizadores precisos de la cita; evitar que un corte suprima el sujeto o divida una medida.
2. Distinguir compromisos futuros, estudios de viabilidad, objetivos generales y acciones ya realizadas antes de guardar el nodo.
3. Evaluar cobertura con un conjunto de medidas anotadas independientemente en el documento completo y cotejarlas con todo el grafo, incluyendo equivalencias semánticas y solapamiento de fragmentos.
4. Revisar los candidatos a omisión y los posibles duplicados antes de crear o fusionar nodos.

## Casos revisados

### 1. Frente Amplio — con propuestas

**Resultado:** Observación. Problema de fidelidad: la fuente propone analizar la pertinencia de un sistema; el nodo lo convierte en crear el beneficio.

**Fragmento:** - Análisis de la pertinencia de la introducción en el sistema de cuidados de larga duración español de las trabajadoras del hogar y cuidados directamente contratadas por las familias; mediante el establecimiento de prestaciones que cubran tanto el salario como las cotizaciones, y un mecanismo que garantice la formación de las profesionales.

**Propuestas enlazadas:**
- Crear un beneficio que pague el sueldo y las cotizaciones de las empleadas del hogar contratadas por familias, y montar un sistema que asegure su capacitación. (`prop_7bcef3d58de7a4b294a01645`)

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_173`.

### 2. Frente Amplio — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** - Haremos efectivo el mandato de que las personas penadas o privadas de libertad siguen formando parte de la sociedad, y sus derechos y libertades no deben verse limitados más allá de lo previsto constitucionalmente. Abandonaremos el concepto de relación de sujeción especial como herramienta para la limitación de derechos y asumiremos la doctrina del Tribunal Constitucional desde el año 2020.

**Propuestas enlazadas:**
- Hacer efectivo que las personas condenadas o presas sigan siendo parte de la sociedad, y que sus derechos y libertades no se limiten más allá de lo que prevé la Constitución. Dejar de usar el concepto de relación de sujeción especial para limitar derechos y aplicar la doctrina del Tribunal Constitucional desde 2020. (`prop_4eb42b77211292f36b9e6bef`)

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_1024`.

### 3. Frente Amplio — con propuestas

**Resultado:** Posible omisión. No se ha encontrado en el fragmento ni en sus vecinos la medida de impulsar modelos de ciencia abierta y ciudadana. Sí se extrajeron las otras dos medidas del mismo texto.

**Fragmento:** - Ciencia abierta, ciudadanía y democratización del sistema: Impulsaremos modelos de ciencia abierta y ciudadana, profundizando en la responsabilidad social del personal investigador. Crearemos el Consejo Ciudadano de Ciencia adscrito al Congreso de los Diputados para dinamizar propuestas ciudadanas en iniciativas legislativas, y potenciaremos la sociedad civil científica (sociedades, reales academias y asambleas) como contrapeso a los grupos de presión corporativos.

**Propuestas enlazadas:**
- Crear un Consejo Ciudadano de Ciencia, ligado al Congreso de los Diputados, para impulsar propuestas de la ciudadanía en iniciativas legislativas. (`prop_1c47a3c76fadf259392098fe`)
- Potenciar a la sociedad civil científica, como sociedades científicas, reales academias y asambleas, para que actúe como contrapeso a los grupos de presión corporativos. (`prop_3b05a9e88f083ea508cc1292`)

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_614`.

### 4. Frente Amplio — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** - Impulsaremos el consumo responsable a través de la aprobación de la Ley de Consumo Sostenible y apoyando iniciativas económicamente viables de comercio justo y financiación alternativa, mejorando la información y sensibilización a los y las consumidoras mediante campañas de sensibilización y etiquetado social y poniendo en marcha programas de compra ética en toda la administración pública.

**Propuestas enlazadas:**
- Aprobar una Ley de Consumo Sostenible para impulsar el consumo responsable. (`prop_038015c72f87466cda89ccfd`)
- Apoyar iniciativas de comercio justo y de financiación alternativa que sean económicamente viables. (`prop_eff62a8541fc2f3941c4907f`)
- Mejorar la información y la sensibilización de las personas consumidoras mediante campañas de sensibilización y etiquetado social. (`prop_6cb738f7f7b5ac0c3f48daca`)
- Poner en marcha programas de compra ética en toda la administración pública. (`prop_5470fbc0b3876b0539f5dc07`)

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_970`.

### 5. Frente Amplio — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** - Protección y promoción de la cultura gitana y la lengua romaní: Impulsaremos medidas para el reconocimiento, protección y difusión del patrimonio cultural del pueblo gitano y la revitalización de la lengua romaní, apoyando la creación cultural gitana y su presencia en las instituciones y políticas culturales públicas.

**Propuestas enlazadas:**
- Reconocer oficialmente el patrimonio cultural del pueblo gitano. (`prop_184575462395475cb6ad9729`)
- Proteger el patrimonio cultural del pueblo gitano. (`prop_c5cc4a47e734a91b2b2ea837`)
- Difundir el patrimonio cultural del pueblo gitano. (`prop_97519bf6d84a59be6fd9c8b0`)
- Fomentar la recuperación y uso de la lengua romaní. (`prop_2518f287e0ecac287bd6904c`)
- Apoyar la producción de obras y actividades culturales de la comunidad gitana. (`prop_fc1f4e390d0b8548465f3557`)
- Facilitar que la comunidad gitana participe en instituciones y políticas culturales del Estado. (`prop_cf8032a95be4332b848e80d7`)

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_278`.

### 6. Frente Amplio — sin propuestas

**Resultado:** Posible omisión. La continuación menciona revisar los umbrales de ofertas anormalmente bajas y penalizar las bajas temerarias. En el fragmento anterior aparece un nodo que dice solo «revisar los umbrales de ofertas»; no recoge la penalización ni completa el alcance.

**Fragmento:** moderadas, revisión de umbrales de ofertas anormalmente bajas y penalizaciones estrictas a las bajas temerarias.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_695`.

### 7. Frente Amplio — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## Cooperación interadministrativa y ejecución presupuestaria

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_776`.

### 8. Frente Amplio — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## Ayuntamientos con recursos y autonomía  
<!-- image -->  
AMPLIO

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_782`.

### 9. Frente Amplio — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## 12.3. Una regla de gasto que no castigue a los ayuntamientos

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_798`.

### 10. Frente Amplio — sin propuestas

**Resultado:** Posible omisión. No hay propuestas enlazadas al fragmento ni a sus vecinos para la declaración obligatoria y automática de zonas tensionadas cuando se cumplan los parámetros, ni para la intervención estatal subsidiaria descrita a continuación.

**Fragmento:** - La declaración de Zona de Mercado Residencial Tensionado (ZMRT) será obligatoria y automática en el momento en que una demarcación cumpla con los parámetros objetivos legalmente establecidos en la Ley de Vivienda (carga de vivienda &gt;30 % de la renta media o incremento acumulado superior al IPC + 3 puntos). Si la comunidad autónoma correspondiente se negase a tramitar la declaración, el Ministerio de Vivienda actuará de forma subsidiaria activando la ZMRT de oficio o a solicitud expresa del

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** ProgramaFrenteAmplio.pdf · **ID del fragmento:** `ProgramaFrenteAmplio_98`.

### 11. PP — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** 196 VIVIR EN EL MEDIO RURAL TENDRÁ FUTURO. Bajaremos los impuestos a quienes viven, invierten y producen en el medio rural. Los jóvenes no pagarán impuestos por adquirir su vivienda habitual en municipios despoblados. Permitiremos repartir entre varios años, a efectos fiscales, los ingresos de una buena cosecha, una venta de madera o una campaña pesquera, y crear una reserva en los años buenos para los malos. Haremos efectivo el Mecanismo Rural de Garantía para que ninguna norma se apruebe sin

**Propuestas enlazadas:**
- Bajar los impuestos a las personas que viven, invierten y producen en el medio rural. (`prop_9e9311bb3422af9e87df3a64`)
- Que los jóvenes no paguen impuestos al comprar su vivienda habitual en municipios despoblados. (`prop_a3b59523df83328fd360ca3f`)
- Permitir repartir entre varios años, a efectos fiscales, los ingresos de una buena cosecha, una venta de madera o una campaña pesquera. (`prop_940848f26898b36b1ec87e2e`)
- Permitir crear una reserva con los ingresos de los años buenos para usarla en los años malos. (`prop_6e85078500b62a6ecbd69265`)
- Hacer efectivo el Mecanismo Rural de Garantía para que ninguna norma se apruebe sin tener en cuenta el medio rural. (`prop_f4422eb8b01f118dd220eff3`)

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_422`.

### 12. PP — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** los órganos colapsados. Publicaremos los tiempos de respuesta y, cada trimestre, las plazas cubiertas por sus titulares. Estableceremos incentivos para los destinos de difícil cobertura. Impulsaremos el proceso de digitalización y la implantación del expediente electrónico en todo el territorio y en todas las jurisdicciones.

**Propuestas enlazadas:**
- Publicar los tiempos de respuesta de los órganos judiciales. (`prop_c2981f2ab9c7e1e87e3615cb`)
- Publicar cada trimestre cuántas plazas han sido cubiertas por sus titulares. (`prop_e8a0b0539ea9b3eef93327d1`)
- Establecer incentivos para los destinos de difícil cobertura. (`prop_95d5825ca9c13746a1a62481`)
- Impulsar la digitalización y la implantación del expediente electrónico en todo el territorio y en todas las jurisdicciones. (`prop_08d5b491ea1d38b491def667`)

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_104`.

### 13. PP — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** nes sacan adelante una familia en solitario asumen cada día responsabilidades que en otros hogares se comparten. Las administraciones deben reconocer esa realidad y facilitarles la vida. Acordaremos con las Comunidades Autónomas un reconocimiento común válido en toda España. Simplificaremos el acceso a los derechos y ayudas existentes y adaptaremos las medidas de conciliación a las necesidades de quienes no pueden turnarse con otro progenitor para cuidar de sus hijos. Criar en solitario no debe

**Propuestas enlazadas:**
- Acordar con las comunidades autónomas un reconocimiento común para las familias monoparentales, válido en toda España. Las familias monoparentales son las formadas por un solo adulto con hijos. (`prop_70767181989b2a8f9d16fe34`)
- Simplificar el acceso a los derechos y ayudas que ya existen para las familias que crían en solitario. (`prop_1ec9c3c1ad4f81a6bfc7011b`)
- Adaptar las medidas de conciliación a las necesidades de quienes no pueden turnarse con otro progenitor para cuidar de sus hijos. Es decir, a las personas que crían sin otro adulto que pueda hacerse cargo de los hijos. (`prop_1f623fa142083e2431bf697e`)

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_369`.

### 14. PP — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** ## 56 REFORZAREMOS EL CONTROL DEL VOTO POR CORREO EN TODO SU RECORRIDO. Garanti-

**Propuestas enlazadas:**
- Reforzar el control del voto por correo en todo su recorrido, desde que se pide hasta que se cuenta. El texto está cortado y no dice todavía cómo se hará. (`prop_56fcd90bc8a5a751762ca676`)

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_165`.

### 15. PP — con propuestas

**Resultado:** Observación. Posible duplicación o solapamiento: un nodo amplio ya incluye el refuerzo obligatorio que otro nodo repite por separado.

**Fragmento:** 215 RECUPERAREMOS LA EXIGENCIA PARA PASAR DE ETAPA, Y QUIEN TENGA DIFICULTADES TENDRÁ APOYO. En la ESO volverá a pasarse de curso con las asignaturas aprobadas. El alumno que vaya mal tendrá refuerzo obligatorio antes de tener que repetir.

**Propuestas enlazadas:**
- Volver a exigir aprobar para pasar de etapa. En la ESO, el alumno pasaría de curso con las asignaturas aprobadas. Quien vaya mal tendría refuerzo obligatorio antes de tener que repetir. (`prop_9931575e48ada35b530bf397`)
- Dar refuerzo obligatorio al alumno que vaya mal antes de que tenga que repetir curso. (`prop_3890d3e9b2b0dccb5ba19e5e`)

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_445`.

### 16. PP — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** El sistema tiene cinco momentos de debilidad que el poder puede aprovechar para imponer sus intereses: cuando necesita apoyos para una investidura, cuando negocia los presupuestos, cuando elige a quienes deben controlarlo, cuando maneja dinero público sin suficiente transparencia y cuando recurre a vías excepcionales para aprobar leyes.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_160`.

### 17. PP — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** Permanezca atento a la campaña para conocer esta nueva medida  
210

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_439`.

### 18. PP — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## RECONSTRUCCIÓN NACIONAL  
<!-- image -->  
pp  
1  
2  
EL PROGRAMA DEL CAMBIO NECESARIO PARA ESPAÑA  
3  
<!-- image -->  
<!-- image -->

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_0`.

### 19. PP — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** | 2.3                                   | EL PODER NO CONTROLARÁ A QUIEN LO VIGILA - Pág. 26                                         |
| 2.4                                   | LA POLÍTICA NUNCA SERÁ UN NEGOCIO - Pág. 28                                                |
| 2.5                                   | EL PARLAMENTO VOLVERÁ A HACER BUENAS LEYES Y A CONTROLAR                                   |

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_9`.

### 20. PP — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## EL PROGRAMA DEL CAMBIO NECESARIO PARA ESPAÑA  
2026  
<!-- image -->  
Pp

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf · **ID del fragmento:** `PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL_520`.

### 21. PSOE — con propuestas

**Resultado:** Observación. Posible falso positivo: el fragmento describe lo que el ministerio afirma haber impulsado, no formula aquí un nuevo compromiso.

**Fragmento:** Desde el Ministerio hemos impulsado un cambio de paradigma que se sustenta en dos ejes: la ampliación de un parque público de vivienda asequible y la defensa de la función social de la vivienda. No existe una dicotomía entre construir y regular; ambas son líneas de trabajo complementarias e imprescindibles. Lo hemos demostrado.

**Propuestas enlazadas:**
- Ampliar el parque público de vivienda asequible, es decir, las casas con precio accesible que gestiona la administración pública. (`prop_011be424fb2bb64858a362a5`)

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_240`.

### 22. PSOE — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** 368. Blindar los principales avances en derechos y libertades civiles, garantizando la máxima protección jurídica del matrimonio igualitario, el derecho a la interrupción voluntaria del embarazo y la eutanasia. 368
369. Profundizar en el reconocimiento pleno de los derechos de las personas con discapacidad, consolidando la actualización constitucional iniciada con la reforma del artículo 49.

**Propuestas enlazadas:**
- Dar la máxima protección legal al matrimonio entre personas del mismo sexo, al derecho a abortar voluntariamente y a la eutanasia, para que no se puedan debilitar con facilidad. (`prop_f7ac09ef98efc93f2478fe16`)
- Seguir avanzando en el reconocimiento completo de los derechos de las personas con discapacidad, dando continuidad a la reforma del artículo 49 de la Constitución. (`prop_1cb14907bde200ca4769b25a`)

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_695`.

### 23. PSOE — con propuestas

**Resultado:** Observación. Posibles falsos positivos: el fragmento expresa objetivos generales sin concretar medidas, pero se guardaron tres propuestas.

**Fragmento:** Queremos una España más verde, pero también más segura, más próspera y más justa. Un país que aproveche el sol, el viento y sus recursos naturales para producir energía limpia y barata, reducir su dependencia del exterior y generar nuevas oportunidades industriales. Que esté mejor preparado para afrontar sequías, incendios e inundaciones. Que proteja el agua, los bosques, nuestros mares y nuestra biodiversidad. Y que convierta la lucha contra el cambio climático en una oportunidad para las

**Propuestas enlazadas:**
- Aprovechar el sol, el viento y los recursos naturales del país para producir energía limpia y barata, reducir la dependencia del exterior y crear nuevas oportunidades industriales. (`prop_59c9dc43b9755fc5f19f4408`)
- Preparar mejor al país para afrontar sequías, incendios e inundaciones. (`prop_199b1d2b105db0b3be556eab`)
- Proteger el agua, los bosques, los mares y la biodiversidad. (`prop_2ef5abccaaf57bd37519ecda`)

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_527`.

### 24. PSOE — con propuestas

**Resultado:** Posible omisión. Se extrajo el compromiso 206, pero no se ha encontrado en el fragmento ni en sus vecinos el compromiso 207 de mejorar la protección social de las personas cuidadoras principales y estudiar la compensación por el impacto laboral. El texto está cortado entre fragmentos.

**Fragmento:** 206. Consolidar el Servicio de Ayuda a Domicilio como servicio público esencial del sistema de dependencia, garantizando junto a las AA.PP. una financiación suficiente y estable, una atención de calidad centrada en las personas y la mejora progresiva de las condiciones laborales de sus profesionales.
207. Mejorar la protección social de las personas que son cuidadoras principales, especialmente quienes asumen esta responsabilidad de manera continuada durante  
<!-- image -->

**Propuestas enlazadas:**
- Convertir el Servicio de Ayuda a Domicilio en un servicio público esencial dentro del sistema de dependencia. Para ello, se quiere garantizar, junto con las administraciones públicas, una financiación suficiente y estable, una atención de calidad centrada en las personas y la mejora progresiva de las condiciones laborales de sus profesionales. (`prop_320434818acddbf7f61f608d`)

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_487`.

### 25. PSOE — con propuestas

**Resultado:** Observación. Falsos positivos de naturaleza temporal: los dos nodos describen logros ya realizados, aunque su texto lo reconoce.

**Fragmento:** adquirido con la Unión Europea de crear 52 centros de atención a víctimas de violencia sexual, alcanzando los 61. Y hemos mejorado la protección económica y las indemnizaciones de los huérfanos y huérfanas de la violencia de género.

**Propuestas enlazadas:**
- Crear centros de atención a víctimas de violencia sexual. El compromiso citado habla de 52 centros, y el texto indica que se alcanzaron 61. Es un logro ya realizado que se presenta como cumplimiento de un acuerdo con la Unión Europea, no una propuesta futura. (`prop_d3e536e0fb19d676695357b2`)
- Mejorar la protección económica y las indemnizaciones de los huérfanos y huérfanas de la violencia de género. Ya se ha hecho, según el texto. (`prop_23c38858bdc5d995e6d01fb8`)

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_614`.

### 26. PSOE — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** | Más ayudas, estabilidad y protección a personas inquilinas                                                                                                                       | Más ayudas, estabilidad y protección a personas inquilinas                                                                      |

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_22`.

### 27. PSOE — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** | y reproductivos de las mujeres y de una sanidad sin sesgos de género ....................................                                                                                  | 82                                                                                                                                             |

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_67`.

### 28. PSOE — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** Por otro lado, la corresponsabilidad constituye también un reto estructural. Las mujeres siguen asumiendo mayoritariamente los cuidados y las tareas domésticas, con consecuencias directas sobre su autonomía económica y su desarrollo profesional. El cuidado debe reconocerse como un derecho de todas las personas y una responsabilidad colectiva, garantizando también los derechos de quienes cuidan.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_617`.

### 29. PSOE — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## Alcanzar una administración pública de calidad para unos servicios públicos mejores

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_786`.

### 30. PSOE — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** histórica en deporte base, escolar y federado como herramienta de bienestar y cohesión.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** PROGRAMAPSOE29N26.pdf · **ID del fragmento:** `PROGRAMAPSOE29N26_394`.

### 31. Podemos — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** animales fallecidos y las causas de su muerte. Impulsaremos una red estatal de adopción y acogida responsable y garantizaremos financiación estable para la gestión de colonias felinas mediante programas de captura, esterilización y retorno, identificación y atención veterinaria, protegiendo también a las personas cuidadoras.

**Propuestas enlazadas:**
- Impulsar una red estatal de adopción y acogida responsable de animales. (`prop_aa70101087e4dd6f2a9a9358`)
- Garantizar financiación estable para gestionar colonias de gatos callejeros mediante captura, esterilización y devolución al lugar de origen, identificación y atención veterinaria, protegiendo también a las personas que las cuidan. (`prop_173b8767ad8333e9ccd6c4ce`)

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_901`.

### 32. Podemos — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** 17. Prohibición de la venta y subasta de vivienda pública. Prohibiremos la venta al sector privado de las viviendas que formen parte del parque público de vivienda. Asimismo, prohibiremos la subasta y venta mediante procedimientos de ejecución de viviendas de titularidad pública, para impedir la pérdida de patrimonio residencial público y garantizar que se destine permanentemente a ampliar el parque público de vivienda y atender las necesidades habitacionales de la población.

**Propuestas enlazadas:**
- Prohibir que las viviendas del parque público de vivienda se vendan a empresas o personas del sector privado. (`prop_f3c4ff969cd5e5cebcf7fff0`)
- Prohibir que las viviendas de titularidad pública se subasten o se vendan mediante procedimientos de ejecución, para evitar que el patrimonio residencial público se pierda. (`prop_49f5b3b255fe498b9ba5943d`)

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_57`.

### 33. Podemos — con propuestas

**Resultado:** Observación. El siguiente fragmento recoge el fondo con el alcance del 100 %; el nodo de este fragmento es más genérico. La segmentación genera solapamiento potencial.

**Fragmento:** - Las familias vulnerables tienen dificultades para la instalación de placas fotovoltaicas por la inversión inicial a realizar, y a pesar de las subvenciones públicas existentes, su coste económico sigue siendo considerable. Por ejemplo, actualmente los particulares pueden subvencionar aproximadamente entre un 30 y un 40% del coste de instalaciones fotovoltaicas. Por ello, una medida tanto de ahorro energético como de política social es la creación de un fondo de financiación para municipios

**Propuestas enlazadas:**
- Crear un fondo de financiación para municipios que ayude a las familias vulnerables a instalar placas fotovoltaicas, que cuestan mucho dinero al principio. El texto lo presenta como una medida de ahorro energético y de política social. (`prop_b8f7e369067130cad0afb8e9`)

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_716`.

### 34. Podemos — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** 160. Presupuesto estable para el Plan Camino. Asegurar la continuidad y dotación presupuestaria suficiente del Plan Camino para garantizar alternativas reales a las mujeres y niñas víctimas de trata y explotación sexual, así como a las mujeres en contextos de prostitución. Se reforzarán los recursos destinados a su atención integral, acceso a vivienda, formación, inserción sociolaboral y autonomía económica, garantizando la financiación plurianual de las entidades especializadas que las

**Propuestas enlazadas:**
- Garantizar que el Plan Camino tenga continuidad y presupuesto suficiente para ofrecer alternativas reales a las mujeres y niñas víctimas de trata y explotación sexual, y a las mujeres en contextos de prostitución. (`prop_864726f5ec5d10fd4c51e9fe`)
- Reforzar los recursos para la atención integral, el acceso a vivienda, la formación, la inserción sociolaboral y la autonomía económica de las mujeres y niñas atendidas por el Plan Camino. (`prop_27dcdd7762c658428192bae4`)
- Garantizar la financiación plurianual de las entidades especializadas que atienden a estas mujeres. (`prop_7f27e04c2aab327ab4b5636e`)

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_361`.

### 35. Podemos — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** características de cada vuelo. Revisaremos las exenciones fiscales y las ayudas al sector aéreo para que la aviación contribuya de forma justa a la reducción de emisiones, destinando los recursos obtenidos a mejorar el ferrocarril y otras alternativas de transporte sostenible. Que volar en un jet privado no salga gratis mientras la gente paga las consecuencias de la crisis climática.

**Propuestas enlazadas:**
- Revisar las exenciones fiscales y las ayudas al sector aéreo para que la aviación contribuya de forma justa a la reducción de emisiones. Los ingresos obtenidos se destinarían a mejorar el ferrocarril y otras alternativas de transporte sostenible. (`prop_70f799b98342f94f1b4e1c0e`)

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_750`.

### 36. Podemos — sin propuestas

**Resultado:** Observación. El encabezado no tiene nodo propio, pero el fragmento siguiente sí contiene un nodo sobre el fondo permanente; no se cuenta como omisión.

**Fragmento:** ## 370. Un fondo permanente frente a la sequía y la crisis climática.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_827`.

### 37. Podemos — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** Las grandes empresas acumulan beneficios históricos y los márgenes empresariales han aumentado, pero esa prosperidad no se reparte de manera justa. Los beneficios de las grandes compañías contrastan con las dificultades de quienes viven de su salario. La inflación de los últimos años ha erosionado la capacidad adquisitiva de los salarios, y las mejoras salariales no se han traducido para muchas familias en una mayor seguridad económica.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_252`.

### 38. Podemos — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** España acaba de protagonizar el mayor rearme de su historia reciente por imperativo de la OTAN. En 2025, el gasto militar español aumentó un 50% hasta alcanzar los 34.200 millones de euros. España fue el país que más incrementó su gasto militar entre las quince mayores potencias militares del mundo.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_162`.

### 39. Podemos — sin propuestas

**Resultado:** Observación. Es la continuación de una medida ya recogida en el fragmento anterior; no se cuenta como omisión.

**Fragmento:** para iniciar y consolidar el proceso de salida y emancipación de la situación de explotación.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_360`.

### 40. Podemos — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** no puede hacerse sobre las espaldas de la clase trabajadora.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf · **ID del fragmento:** `programa-electoral-paz-casa-y-trabajo_689`.

### 41. Sumar — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** - 05 Dignificar y fortalecer los cuidados de larga duración, reconociendo la labor de los profesionales y promoviendo modelos de atención centrados en la persona. Mejorar las condiciones laborales, el reconocimiento profesional y la formación continua y especializada de quienes trabajan en centros residenciales y servicios de atención a personas mayores, dependientes o en situación de fragilidad. Impulsar redes de cuidados comunitarios, favoreciendo la coordinación entre profesionales,

**Propuestas enlazadas:**
- Mejorar las condiciones laborales de las personas que trabajan en centros residenciales y en servicios de atención a personas mayores, dependientes o en situación de fragilidad. (`prop_581ce377a299553e623ee85a`)
- Reconocer la labor de los profesionales que trabajan en centros residenciales y servicios de atención a personas mayores, dependientes o en situación de fragilidad. (`prop_08c62e30d0002610a94abc6e`)
- Ofrecer formación continua y especializada a quienes trabajan en centros residenciales y servicios de atención a personas mayores, dependientes o en situación de fragilidad. (`prop_4b49a30c78dda47fafff7631`)
- Impulsar redes de cuidados comunitarios, favoreciendo la coordinación entre profesionales. (`prop_91314ed8dc315d172b8d0878`)

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_191`.

### 42. Sumar — con propuestas

**Resultado:** Observación. Posibles falsos positivos: se guardaron dos aspiraciones sin instrumentos concretos; el propio nodo indica que una de ellas no detalla medidas.

**Fragmento:** Los momentos más frágiles de la vida piden compañía, no soledad. Queremos que ninguna mujer afronte un embarazo difícil sin apoyo ni información, y que nadie llegue al final de su vida sin cuidados paliativos ni acompañamiento. Sobre estas cuestiones conviven en nuestro partido sensibilidades distintas, y nos une lo esencial: prevenir, acompañar y cuidar con respeto a cada persona en su decisión.

**Propuestas enlazadas:**
- Dar apoyo e información a las mujeres que afrontan un embarazo difícil. El partido dice que quiere que ninguna mujer pase por ello sin ayuda ni información, pero el texto no concreta qué medidas concretas tomaría. (`prop_d5b7709504fe671aee2914d8`)
- Ofrecer cuidados paliativos y acompañamiento a las personas al final de su vida. El partido quiere que nadie llegue al final de su vida sin estos cuidados. (`prop_8a5c27d1512acb0d6a92170b`)

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_211`.

### 43. Sumar — con propuestas

**Resultado:** Posible omisión. Se extrajo la protección para huérfanos, pero no aparece en este fragmento ni en sus vecinos el compromiso de garantizar el reconocimiento de ayudas y derechos de víctimas en toda la UE. La ampliación temporal de subsidios queda cortada y su nodo vecino es impreciso.

**Fragmento:** temporal de los subsidios y garantizar el reconocimiento de las ayudas y derechos de las víctimas en toda la Unión Europea. Establecer, asimismo, una protección económica y social estable y prolongada para los huérfanos y huérfanas de la violencia de género.

**Propuestas enlazadas:**
- Establecer una protección económica y social estable y prolongada para los huérfanos y huérfanas de la violencia de género. (`prop_3085a14e38dfdb4d6603f210`)

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_391`.

### 44. Sumar — con propuestas

**Resultado:** Observación. Posibles falsos positivos: se guardaron tres orientaciones generales sin compromisos operativos concretos en el fragmento.

**Fragmento:** ## Convivencia  
Te interesa si te importa: Derechos y democracia  
La diversidad de orígenes, creencias y formas de vida es una riqueza, pero solo cuando nos conocemos y nos tratamos como iguales. Frente a los discursos que siembran miedo y señalan a colectivos enteros, apostamos por la mediación, la educación para la paz y la justicia restaurativa. Queremos barrios y pueblos donde nadie sea sospechoso por su nombre, su color de piel o su religión.

**Propuestas enlazadas:**
- Apostar por la mediación como forma de resolver conflictos entre personas y colectivos. El texto no fija plazos, cifras ni instrumentos concretos para ello. (`prop_372aac510c296bb64d9881c2`)
- Apostar por la educación para la paz como herramienta de convivencia. El texto no fija plazos, cifras ni instrumentos concretos para ello. (`prop_1304e833063c44b234924661`)
- Apostar por la justicia restaurativa, un enfoque que busca reparar el daño causado entre la persona que ha cometido una falta o delito y quienes lo han sufrido. El texto no fija plazos, cifras ni instrumentos concretos para ello. (`prop_0df15d8226f355e6bfdb7385`)

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_65`.

### 45. Sumar — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** - 03 Poner fin a la externalización de fronteras, y recuperar la autonomía de esta competencia junto con la UE promoviendo una política común y digna para las personas que quieren rehacer su vida de manera digna.

**Propuestas enlazadas:**
- Dejar de trasladar el control de las fronteras a otros países. Recuperar el control propio de esta competencia, junto con la Unión Europea, con una política común y digna para las personas que quieren rehacer su vida. (`prop_db449e858454a27fd6ae6b85`)

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_249`.

### 46. Sumar — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** |     | 30   | Prisiones y reinserción social                                     |  86 |
|     | 31   | Cooperación internacional                                          |  88 |
| 888 | 32   | Repoblación rural                                                  |  91 |
| ı   | +    | Fuentes documentales y aportaciones de la sociedad civil           |  93 |  
ETIQUETAS TRANSVERSALES

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_10`.

### 47. Sumar — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## COMPROMISOS MEDIBLES 2026-2030

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_373`.

### 48. Sumar — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## COMPROMISOS MEDIBLES 2026-2030

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_316`.

### 49. Sumar — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## COMPROMISOS MEDIBLES 2026-2030

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_207`.

### 50. Sumar — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## COMPROMISOS MEDIBLES 2026-2030

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Castellano.pdf · **ID del fragmento:** `Castellano_450`.

### 51. VOX — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** - Reducir el tipo del Impuesto de Sociedades con el fin de promover la dinamización de nuestra economía, el crecimiento de nuestras empresas y la creación efectiva de empleo.
- Apoyo a los trabajadores autónomos. Cuota de cero euros si los ingresos no llegan al Salario Mínimo Interprofesional y, superado dicho umbral, una cuota progresiva desde los 50 euros en función de sus ingresos.

**Propuestas enlazadas:**
- Bajar el tipo del Impuesto de Sociedades, que es el impuesto que pagan las empresas por sus beneficios. El objetivo es impulsar la economía, hacer crecer las empresas y crear empleo de forma efectiva. (`prop_5ef41cbc00e80a27cf774d2e`)
- Cuota de cero euros para los trabajadores autónomos cuyos ingresos no lleguen al Salario Mínimo Interprofesional. Si sus ingresos superan ese umbral, pagarían una cuota progresiva desde 50 euros, que sube según sus ingresos. (`prop_93d9381e49ae4c95e3642cfb`)

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_12`.

### 52. VOX — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** licencias ni registros adicionales. Garantizar la unidad del mercado nacional mediante la eliminación de trabas administrativas y duplicidades regulatorias: no puede ser que

**Propuestas enlazadas:**
- Garantizar que el mercado nacional sea uno solo, eliminando los trámites administrativos innecesarios y las normas que se repiten entre administraciones. Se pide quitar obstáculos que frenan la actividad económica en todo el país. (`prop_f1d4d147bdba6fe89beee982`)

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_55`.

### 53. VOX — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** 10. Endurecimiento de los requisitos de adquisición de la nacionalidad española. Revisión de las concesiones fraudulentas de la nacionalidad. Aumento de los supuestos de pérdida de nacionalidad española para los españoles no de origen en casos de delitos graves o reiterados.
11. Supresión de la institución del arraigo como forma de atajar la inmigración ilegal y revocación de las pasarelas rápidas para adquirir la nacionalidad española.

**Propuestas enlazadas:**
- Endurecer los requisitos para obtener la nacionalidad española. (`prop_74c9275ef8cc48281f22e7a7`)
- Revisar las concesiones de nacionalidad española que se consideren fraudulentas. (`prop_1ce4b3956f759e025f327389`)
- Aumentar los casos en los que se puede quitar la nacionalidad española a los españoles que no lo son de origen, cuando cometan delitos graves o reiterados. (`prop_813b68808fd8940433ae9fb0`)
- Eliminar el arraigo como vía para regularizar la situación de los inmigrantes, con el objetivo de frenar la inmigración ilegal. (`prop_4ac61c3900e244a9ef5e4404`)
- Revocar las pasarelas rápidas para adquirir la nacionalidad española. (`prop_21c64c7dfbcc55776a24fad1`)

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_28`.

### 54. VOX — con propuestas

**Resultado:** Posible omisión. Se extrajo la representación de las selecciones; no se han encontrado en este fragmento ni en sus vecinos el compromiso relativo al deporte femenino ni el impulso de becas a deportistas. Las rebajas fiscales y el apoyo a clubes aparecen en el siguiente fragmento.

**Fragmento:** 78. Fomento del deporte como motor de desarrollo y cohesión nacional. Despolitizar el deporte y garantizar que las selecciones nacionales representen a España en las competiciones internacionales, reforzando la Unidad Nacional frente a las cesiones al separatismo. Compromiso con la defensa del deporte femenino, que debe regirse por criterios biológicos y deportivos objetivos para garantizar la igualdad real en la competición. Impulso de becas a deportistas, rebajas fiscales y apoyo a clubes y

**Propuestas enlazadas:**
- Hacer que las selecciones nacionales representen a España en las competiciones internacionales, sin que el deporte esté politizado. El partido lo vincula a reforzar la unidad nacional frente a las cesiones al separatismo. (`prop_2ec6e3af77cb57466322c7d5`)

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_96`.

### 55. VOX — con propuestas

**Resultado:** Sin omisión evidente. Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada.

**Fragmento:** - Fomentar la industria turística mediante empleos de calidad y garantizando la convivencia y la preservación de la identidad de nuestros barrios. Adoptar medidas fiscales y de promoción interior y exterior de esta industria para crear empleo y riqueza, y para vertebrar esa España abandonada por los sucesivos gobiernos. Fomento del turismo rural, de montaña o interior, y apoyo a la conservación y difusión de nuestro patrimonio natural, cultural y artístico.  
<!-- image -->  
<!-- image -->

**Propuestas enlazadas:**
- Impulsar el turismo creando empleos de calidad, cuidando que convivan bien vecinos y visitantes y que los barrios conserven su identidad. (`prop_47d6dacb8f2e87701f6e8377`)
- Aplicar medidas fiscales y de promoción del sector turístico, dentro y fuera del país, para crear empleo y riqueza y para reforzar las zonas de España que, según el partido, han sido abandonadas por los gobiernos anteriores. (`prop_08e4f9d6627e4f6f2caef94b`)
- Impulsar el turismo rural, de montaña e interior, y apoyar la conservación y difusión del patrimonio natural, cultural y artístico. (`prop_5aef878fea2f266b2f65fbe6`)

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_26`.

### 56. VOX — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## PROGRAMA ELECTORAL  
<!-- image -->

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_1`.

### 57. VOX — sin propuestas

**Resultado:** Posible omisión. La continuación completa la medida de garantizar la idoneidad, imparcialidad, competencia e independencia del Fiscal General del Estado. Los nodos del fragmento anterior no recogen esa medida.

**Fragmento:** competencia profesional e independencia del Fiscal General del Estado.

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_125`.

### 58. VOX — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ES SENTIDO COMÚN  
31  
Ruta ES SENTIDO COMÚN  
Ruta  
3  
32  
<!-- image -->

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_63`.

### 59. VOX — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** ## ÍNDICE  
| ·   | Ceuta y Melilla ......... 7             |              |
|-----|-----------------------------------------|--------------|
| ·   | Economía, industria y energía ......... | 9            |
| ·   | Inmigración ......... 15                |              |
| ·   | Prioridad nacional ......... 19         |              |
| ·   | Vivienda ......... 23                   |              |
| ·   | Desregulación ......... 27              |              |

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_4`.

### 60. VOX — sin propuestas

**Resultado:** Sin omisión evidente. No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación.

**Fragmento:** VOTA

**Propuestas enlazadas:**
- Ninguna.

**Fuente:** Programa-completo-A5-1.pdf · **ID del fragmento:** `Programa-completo-A5-1_0`.
