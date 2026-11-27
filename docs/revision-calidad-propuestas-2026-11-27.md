# Revisión de calidad de propuestas — 27 de noviembre de 2026

## Alcance y método

Revisión del asistente, no validación humana. Se extrajeron 6.316 nodos Propuesta de Memgraph y se seleccionó una propuesta por cada combinación partido-tema presente: 54 estratos, nueve por cada uno de los seis partidos. Dentro de cada estrato se eligió de forma reproducible por un hash del identificador. Se cotejaron resumen, cita y fragmento enlazado; cuando el fragmento estaba cortado, se dejó constancia.

La muestra tiene igual número de casos por estrato, no es proporcional al tamaño de cada grupo y no permite extrapolar directamente sus porcentajes al conjunto. Solo evalúa propuestas que llegaron al grafo: no mide propuestas omitidas por el extractor ni la calidad completa del PDF o sus páginas.

## Resultado de la muestra

- 47 de 54: no se detectó un problema claro de fidelidad o de naturaleza de la medida en la revisión del fragmento disponible. Esto no garantiza ausencia de errores.
- 1 de 54: interpretación cuestionable de la fuente (caso 3).
- 2 de 54: aspiraciones generales tratadas como propuestas (casos 19 y 21).
- 1 de 54: acción descrita como ya realizada presentada como propuesta futura (caso 27).
- 3 de 54: explicación o fuente insuficiente sin más contexto (casos 2, 34 y 45).
- Las 54 citas de la muestra aparecen literalmente en al menos un fragmento asociado, normalizando espacios. Eso no garantiza que la explicación sea fiel al contexto.
- Como observación independiente de la categoría anterior, hay dos asignaciones temáticas discutibles en la muestra (casos 2 y 47). La clasificación puede ser multidisciplinar; no se han cambiado sus temas automáticamente.

## Duplicados: comprobación del conjunto

En los 6316 nodos se detectaron 28 grupos de una misma cita normalizada dentro del mismo partido (34 nodos adicionales respecto a uno por grupo). Una cita igual no demuestra que haya duplicado: en los primeros cinco grupos revisados, las propuestas separan acciones diferentes de una misma frase, por lo que no deben fusionarse automáticamente.

Como señales más estrictas se encontraron 1 grupo con texto idéntico normalizado por partido (1 nodo adicional) y 3 grupos con cita y acción idénticas normalizadas por partido (3 nodos adicionales). Son candidatos para revisión, no un recuento de duplicados confirmados. Los identificadores y la muestra completa están en `cache/muestra-calidad-20261127.json`.

## Qué hacer con los hallazgos

1. Separar en el modelo medidas futuras, aspiraciones, hechos realizados y diagnósticos, con un estado de revisión y sin convertirlos automáticamente en compromisos.
2. Recuperar contexto del fragmento anterior y siguiente cuando una cita quede cortada o contenga referencias ambiguas; validar la explicación contra ese contexto.
3. Revisar los candidatos estrictos a duplicado por acción, fuente y alcance; conservar medidas diferentes aunque compartan cita.
4. Incorporar una taxonomía más detallada y varias etiquetas por medida, con revisión humana cuando el tema sea dudoso.
5. Evaluar cobertura con fragmentos originales anotados, incluidos los que produjeron cero propuestas: revisar solo nodos existentes no detecta omisiones.

## Revisión individual

### 1. Frente Amplio — Educación

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Impulsar la colaboración entre centros educativos, universidades, archivos y asociaciones memorialistas para fomentar el conocimiento histórico.

**Cita:** la colaboración entre centros educativos, universidades, archivos y asociaciones memorialistas para fomentar el conocimiento histórico

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_7721711660abb0c250530779`.

### 2. Frente Amplio — Empleo

**Resultado:** requiere contexto. La explicación habla de «el programa» sin identificar el Plan Corresponsables; la fuente sí lo identifica.

**Explicación:** Eliminar los recortes y transformar el programa en un sistema público que ayude a cuidar a los niños y a otras personas que necesitan atención.

**Cita:** revertiremos los recortes para convertirlo en un auténtico sistema público de apoyo a los cuidados

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_9cf656e67f42a0c640c4076c`.

**Tema a revisar:** El Plan Corresponsables trata de cuidados y conciliación; Empleo es discutible como tema único.

### 3. Frente Amplio — Fiscalidad

**Resultado:** fidelidad cuestionable. La fuente trata de cómo computar el impuesto en el sistema de financiación autonómica; la explicación lo presenta como valoración de bienes para calcular el impuesto.

**Explicación:** Calcular el Impuesto de Sucesiones y Donaciones con un valor de referencia actualizado para los bienes. Este impuesto se paga al heredar o recibir donaciones.

**Cita:** el de Sucesiones y Donaciones por un valor normativo actualizado

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_6aa6ced8fc0f74508a60b25c`.

### 4. Frente Amplio — Medio Ambiente

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Usar la energía renovable del país para cambiar la forma en que producimos, con una política industrial verde.

**Cita:** Aprovecharemos el potencial renovable de España para transformar nuestro modelo productivo gracias a una política industrial verde

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_515b10fb1019c8f1739372a7`.

### 5. Frente Amplio — Otros

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Revisar los Acuerdos de 1979 con la Santa Sede y con las otras confesiones religiosas, incluida la legislación de privilegio que se deriva de ellos.

**Cita:** Revisaremos los Acuerdos de 1979 con la Santa Sede, así como con las otras confesiones religiosas, incluyendo la legislación de privilegio que se deriva de los mismos.

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_03eefc89f7c70c5e1845c1f1`.

### 6. Frente Amplio — Pensiones

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Incluir en la Constitución que ninguna pensión pueda ser inferior al SMI (salario mínimo interprofesional).

**Cita:** que ninguna sea inferior al SMI

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_b238432e60618ee78c72990e`.

### 7. Frente Amplio — Sanidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Incrementar la cantidad de profesionales de salud mental, como psiquiatras y psicólogos, para alcanzar al menos 10 por cada 100.000 habitantes.

**Cita:** aumentaremos las ratios de profesionales (psiquiatría, psicología clínica, enfermería especializada, trabajo social, terapeutas y expertos por experiencia) hasta un mínimo de 10 por cada 100.000 habitantes

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_668b29f7c4f40ea6d838e4ab`.

### 8. Frente Amplio — Seguridad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Extender la asistencia jurídica gratuita a víctimas de violencia sexual y vicaria.

**Cita:** víctimas de violencia sexual y vicaria

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_b79e128be5462fc5ebd41c2c`.

### 9. Frente Amplio — Vivienda

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Hacer que la nueva Agencia Estatal de la Vivienda trabaje junto a las comunidades autónomas y los ayuntamientos que ya tengan equipos de inspección y sanción.

**Cita:** Se complementará y coordinará con las comunidades autónomas y ayuntamientos que ya dispongan de equipos de inspección y sanción

**Fuente:** ProgramaFrenteAmplio.pdf. **ID:** `prop_830c09a382f853f7880b3673`.

### 10. PP — Educación

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Firmar los conciertos educativos por un mínimo de seis años en todas las etapas educativas.

**Cita:** Los conciertos durarán al menos seis años en todas las etapas

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_9b1a80b255302907a30511b3`.

### 11. PP — Empleo

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Aprobar una clasificación profesional de los médicos y demás profesionales que reconozca su formación, su capacitación y su responsabilidad.

**Cita:** aprobaremos una clasificación profesional que reconozca su formación, su capacitación y su responsabilidad

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_8810baa9dc54af139ac4d611`.

### 12. PP — Fiscalidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Permitir que las familias con un enfermo de cáncer, ELA u otra enfermedad grave deduzcan en el IRPF (impuesto sobre la renta) los gastos acreditados derivados del tratamiento y los cuidados.

**Cita:** Las familias con un enfermo de cáncer, ELA u otra enfermedad grave se deducirán en el IRPF los gastos acreditados derivados del tratamiento y los cuidados.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_9b38e53226f0bb7614683395`.

### 13. PP — Medio Ambiente

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Modernizar y ampliar los medios aéreos de lucha contra incendios.

**Cita:** modernizaremos y ampliaremos los medios aéreos

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_992e98efff26842a0658668c`.

### 14. PP — Otros

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Crear una autoridad única que dirija toda la política migratoria: la entrada, la permanencia, el retorno y la integración de personas extranjeras. Esta autoridad coordinaría a los departamentos implicados y al resto de administraciones.

**Cita:** HABRÁ UNA AUTORIDAD ÚNICA PARA TODA LA POLÍTICA MIGRATORIA. Una autoridad única dirigirá la entrada, la permanencia, el retorno y la integración, y coordinará a los departamentos implicados y al resto de administraciones.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_7f91fd8947cf1a3508e688c1`.

### 15. PP — Pensiones

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Aprobar una ley que proteja la caja única de la Seguridad Social. Las cotizaciones seguirán pagando las pensiones y las prestaciones en toda España, sin repartir los recursos por territorios.

**Cita:** Blindaremos legalmente la caja única de la Seguridad Social: las cotizaciones seguirán financiando las pensiones y prestaciones en toda España, sin dividir los recursos por territorios.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_81e5ff549ecfb32e47db2df3`.

### 16. PP — Sanidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Reforzar la vacunación, los cribados, el diagnóstico precoz, los hábitos saludables y el envejecimiento activo.

**Cita:** refuerce la vacunación, los cribados, el diagnóstico precoz, los hábitos saludables y el envejecimiento activo

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_94935baf87acdb0dc1272932`.

### 17. PP — Seguridad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Reforzar físicamente la frontera de Ceuta.

**Cita:** Fortaleceremos físicamente la frontera y reclamaremos la cooperación de Marruecos en las readmisiones.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_1521db1081a194fe38d2df22`.

### 18. PP — Vivienda

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Reformar la Ley de Propiedad Horizontal para que las comunidades de propietarios puedan pedir al juez el desalojo de una vivienda ocupada.

**Cita:** Reformaremos la Ley de Propiedad Horizontal para que las comunidades de propietarios puedan pedir al juez el desalojo.

**Fuente:** PROGRAMA-ELECTORAL-PP-2026-RECONSTRUCCION-NACIONAL.pdf. **ID:** `prop_e0d07b4a0d23b0437d229a09`.

### 19. PSOE — Educación

**Resultado:** aspiración. La fuente presenta la educación gratuita de 0 a 18 años como una aspiración, sin una medida concreta en el fragmento. El nodo empieza con «Garantizar».

**Explicación:** Garantizar una educación pública y gratuita desde los 0 a los 18 años. Es una aspiración del partido que aparece en el texto como parte de su visión de país.

**Cita:** una educación pública y gratuita de los 0 a los 18 años

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_91159fb794fdf2c9bd77baf7`.

### 20. PSOE — Empleo

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Evaluar cada cierto tiempo los resultados de las políticas de empleo para comprobar si generan más oportunidades de trabajo.

**Cita:** Evaluar periódicamente los resultados para comprobar si las medidas se traducen en más oportunidades de empleo.

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_9d6df819191167d33fbc0345`.

### 21. PSOE — Fiscalidad

**Resultado:** aspiración. La fuente expresa un deseo genérico sobre contribución fiscal, sin una medida específica en este fragmento.

**Explicación:** Hacer que los ultrarricos y las grandes empresas paguen los impuestos que les corresponden.

**Cita:** Y que los ultrarricos y las grandes empresas contribuyan con los impuestos que les corresponden

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_f8e2f528765fbdb02e41e279`.

### 22. PSOE — Medio Ambiente

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Proponer un Pacto de Estado frente a la Emergencia Climática, que serviría como hoja de ruta para que el país sea más resistente a los fenómenos extremos del cambio climático.

**Cita:** Nuestra propuesta de Pacto de Estado frente a la Emergencia Climática sirve como hoja de ruta para hacernos más resilientes

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_4af5b6b8ef6e979736920483`.

### 23. PSOE — Otros

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Ampliar la transparencia sobre el patrimonio, las actividades y las incompatibilidades de los cargos públicos. Es decir, que se conozca mejor qué bienes tienen, a qué se dedican y qué actividades no pueden realizar.

**Cita:** ampliar la transparencia del patrimonio, las actividades y las incompatibilidades de los cargos públicos

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_df12a22d653747fc9edb06a3`.

### 24. PSOE — Pensiones

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Acabar poco a poco con la alternatividad de las mutualidades, de modo que queden solo para la previsión social complementaria (ahorro privado para la jubilación que va más allá de la pensión pública).

**Cita:** poner fin progresivamente a la alternatividad de las mutualidades, reservándolas a la previsión social complementaria.

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_6ed4010cef83f075a2d13054`.

### 25. PSOE — Sanidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Desplegar el Plan Sonríe, un plan de salud bucodental pública (salud de la boca y los dientes).

**Cita:** Desplegar el Plan Sonríe: salud bucodental pública.

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_50825ac132da18ab6bce6393`.

### 26. PSOE — Seguridad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Incorporar la evacuación y el rescate de animales en la protección civil ante emergencias.

**Cita:** Incorporar evacuación y rescate animal en protección civil ante emergencias

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_cbb6660881300e311109c9cc`.

### 27. PSOE — Vivienda

**Resultado:** acción ya realizada. La fuente dice «hemos introducido» un cambio; el nodo lo presenta como una actuación futura.

**Explicación:** Hacer que las viviendas construidas con dinero de la Administración General del Estado nunca puedan usarse para la especulación, y que sigan siendo públicas para siempre.

**Cita:** que las viviendas que se construyan con recursos de la Administración General del Estado nunca puedan servir a la especulación

**Fuente:** PROGRAMAPSOE29N26.pdf. **ID:** `prop_a9a23e2fdf044f9b1254786c`.

### 28. Podemos — Educación

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Paralizar la concesión de nuevas licencias privadas para centros de Educación Infantil de 0 a 3 años.

**Cita:** paralizaremos la concesión de nuevas licencias privadas

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_e9b4afca1b1b9721254da53c`.

### 29. Podemos — Empleo

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Garantizar que se apliquen de verdad los protocolos contra el acoso laboral y la violencia de género en las instituciones científicas, tanto públicas como privadas.

**Cita:** Garantizaremos la aplicación efectiva de los protocolos contra el acoso laboral y la violencia de género en las instituciones científicas públicas y privadas.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_7c0987325db92be44d0db803`.

### 30. Podemos — Fiscalidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Quitar los beneficios fiscales que hoy se aplican en el IRPF (el impuesto sobre la renta de las personas físicas) a los propietarios que alquilan sus viviendas. El partido quiere hacerlo para frenar la compra de viviendas como inversión especulativa y para que más viviendas salgan al mercado y bajen los precios.

**Cita:** Derogaremos los beneficios fiscales aplicados en el IRPF a los caseros para desincentivar la inversión especulativa en vivienda y movilizar todas esas viviendas para bajar los precios.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_5f7e4b97fdcfd2ae0b9a57bb`.

### 31. Podemos — Medio Ambiente

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Implantar en la ley sistemas de depósito, devolución y retorno de envases.

**Cita:** implantará sistemas de depósito, devolución y retorno de envases

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_0a435a0cd37b5a2f84a64243`.

### 32. Podemos — Otros

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Impulsar una revisión de las relaciones diplomáticas con el gobierno sirio. El partido quiere que se revisen las relaciones oficiales entre España y el gobierno de Siria.

**Cita:** Impulsaremos una revisión de las relaciones diplomáticas con el gobierno sirio.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_ae2ed654462785778df60188`.

### 33. Podemos — Pensiones

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Hacer compatible la pensión de viudedad con la pensión de jubilación para las parejas de hecho, en las mismas condiciones que en el matrimonio. Así se eliminarían las discriminaciones entre tipos de convivencia.

**Cita:** Garantizaremos la compatibilidad de la pensión de viudedad con la pensión de jubilación para las parejas de hecho, en igualdad de condiciones que en el matrimonio, eliminando las discriminaciones y asegurando la protección económica de todas las formas de convivencia familiar.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_657d2e01168b3e10afacd10f`.

### 34. Podemos — Sanidad

**Resultado:** requiere contexto. La explicación habla de «los tratamientos» sin identificar cuáles; el fragmento comienza a mitad de una idea.

**Explicación:** Regular los protocolos de seguimiento de los tratamientos para que no se conviertan en obstáculos al acceso ni al mantenimiento de los tratamientos.

**Cita:** regulará los protocolos de seguimiento para que no se conviertan en obstáculos al acceso o mantenimiento de los tratamientos

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_b61919031b51d4247344abec`.

### 35. Podemos — Seguridad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Garantizar que el Plan Camino tenga continuidad y presupuesto suficiente para ofrecer alternativas reales a las mujeres y niñas víctimas de trata y explotación sexual, y a las mujeres en contextos de prostitución.

**Cita:** Asegurar la continuidad y dotación presupuestaria suficiente del Plan Camino para garantizar alternativas reales a las mujeres y niñas víctimas de trata y explotación sexual, así como a las mujeres en contextos de prostitución.

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_864726f5ec5d10fd4c51e9fe`.

### 36. Podemos — Vivienda

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Perseguir la discriminación en el acceso al alquiler por motivos como el origen, la nacionalidad, la situación administrativa, la religión o la orientación sexual, entre otros. Impedir que se rechace a personas por esas razones.

**Cita:** Perseguiremos especialmente la discriminación racista, capacitista, xenófoba y LGTBIfóbica en el acceso al alquiler, impidiendo que se rechace a personas por su origen, nacionalidad o situación administrativa, racialización, orientación ideológica, religión, orientación sexual, edad,

**Fuente:** programa-electoral-paz-casa-y-trabajo.pdf. **ID:** `prop_4c904591da132c5af97c151c`.

### 37. Sumar — Educación

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Aprobar una ley básica que reduzca poco a poco el número máximo de alumnos por aula: 20 en Infantil y Primaria, y 25 en ESO y Bachillerato. Habrá límites específicos en Formación Profesional.

**Cita:** Aprobar una ley básica que reduzca progresivamente las ratios máximas a 20 estudiantes por aula en Infantil y Primaria y 25 en ESO y Bachillerato, con límites específicos en Formación Profesional.

**Fuente:** Castellano.pdf. **ID:** `prop_01db7d8917e67eb9a0d66b7d`.

### 38. Sumar — Empleo

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Impulsar un Plan Estatal de Empleo Sénior, es decir, un plan de alcance estatal para ayudar a las personas mayores de 50 años a encontrar y mantener trabajo. Incluiría incentivos (ayudas) para la contratación estable de estas personas, programas de formación y recualificación profesional (aprender nuevas habilidades para cambiar de trabajo o adaptarse), medidas contra el edadismo laboral (la discriminación por edad en el trabajo) y servicios especializados de orientación laboral.

**Cita:** Impulsar un Plan Estatal de Empleo Sénior que contemple incentivos a la contratación estable de personas mayores de 50 años, programas específicos de formación y recualificación profesional, medidas contra el edadismo laboral y servicios especializados de orientación laboral

**Fuente:** Castellano.pdf. **ID:** `prop_979a6cf2fd64b6004d7715a7`.

### 39. Sumar — Fiscalidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Establecer que las grandes fortunas, las personas con más de 50 millones de euros en patrimonio neto, paguen al menos un 3 % de impuestos efectivos sobre ese patrimonio, para 2027. Se trata de una medida nueva.

**Cita:** Grandes patrimonios (> 50 M€ netos)             | Medida nueva                   | Tributación efectiva mínima del 3 %

**Fuente:** Castellano.pdf. **ID:** `prop_96d8163473ad71e2752e976b`.

### 40. Sumar — Medio Ambiente

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Desarrollar la Ley de Restauración de la Naturaleza para recuperar los ecosistemas terrestres y marinos. Según el texto, esto tiene impacto en el bienestar de las personas.

**Cita:** Desarrollo de la Ley de Restauración de la Naturaleza para recuperar los ecosistemas terrestres y marinos

**Fuente:** Castellano.pdf. **ID:** `prop_32994f00056fc4e467f98925`.

### 41. Sumar — Otros

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Que los consejos de juventud tengan que ser consultados antes de aprobar normas que les afecten. Es decir, deben ser consultados antes de que se aprueben normas que afecten a los jóvenes.

**Cita:** los consejos de juventud tengan que ser consultados antes de aprobar normas que les afecten

**Fuente:** Castellano.pdf. **ID:** `prop_356fb7e7a00309bf6108e02d`.

### 42. Sumar — Pensiones

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Ampliar los periodos que se cuentan como cotizados para la jubilación en los casos de crianza de menores y de atención a familiares dependientes. Esto incluiría también los casos en que los cuidados hayan provocado interrupciones de la actividad laboral que hoy no cubren los mecanismos actuales.

**Cita:** ampliando los períodos computables como cotizados para la jubilación por crianza de menores y atención a familiares dependientes, incluso cuando los cuidados hayan provocado interrupciones de la actividad laboral no cubiertas por los mecanismos actuales

**Fuente:** Castellano.pdf. **ID:** `prop_db0c197fa9d56314158d62da`.

### 43. Sumar — Sanidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Garantizar que la atención sanitaria universal reconocida en el Real Decreto-ley 7/2018 se aplique de forma efectiva, y avanzar en esa universalidad. La norma se desarrolla mediante el Real Decreto 180/2026.

**Cita:** Consolidar y avanzar en la universalidad de la atención sanitaria reconocida en el Real Decreto-ley 7/2018, de 27 de julio, y desarrollada mediante el Real Decreto 180/2026, de 11 de marzo, garantizando su aplicación efectiva

**Fuente:** Castellano.pdf. **ID:** `prop_8cbb0b0ebf9a6ee82fed3e09`.

### 44. Sumar — Seguridad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Garantizar que todo el personal, sin excepciones por razón de su categoría o cargo, esté sujeto a los mismos controles de seguridad en el acceso a los centros penitenciarios.

**Cita:** garantizar que todo el personal, sin excepciones por razón de su categoría o cargo, esté sujeto a los mismos controles de seguridad en el acceso a los centros penitenciarios

**Fuente:** Castellano.pdf. **ID:** `prop_159292e994054163f4e5d1bd`.

### 45. Sumar — Vivienda

**Resultado:** fuente incompleta. El fragmento empieza por «Estatal de Vivienda»; no permite comprobar por sí solo el nombre completo ni el verbo de creación.

**Explicación:** Crear un Fondo Estatal de Vivienda con presupuesto propio y reservas de vivienda pública, financiado en colaboración con las comunidades autónomas.

**Cita:** Estatal de Vivienda, con presupuesto propio y reservas de vivienda pública y financiación en colaboración con las comunidades autónomas

**Fuente:** Castellano.pdf. **ID:** `prop_2b8b3d1783be05823ba17dbf`.

### 46. VOX — Educación

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Derogar la LOMLOE, la ley de educación vigente, y recuperar una enseñanza basada en el esfuerzo, el saber, el mérito, la exigencia, la disciplina y la responsabilidad personal.

**Cita:** Derogación de la LOMLOE y recuperación de una enseñanza basada en el esfuerzo, el saber, el mérito, la exigencia, la disciplina y la responsabilidad personal

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_47896a38b3a699d07dda06b7`.

### 47. VOX — Empleo

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Aprobar un plan de inversiones para recuperar la prosperidad del Campo de Gibraltar.

**Cita:** Plan de inversiones para recuperar la prosperidad del Campo de Gibraltar.

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_78b949ce54d33a6704afc93d`.

**Tema a revisar:** La medida es un plan de inversión territorial; el fragmento no menciona una política de empleo concreta.

### 48. VOX — Fiscalidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Hacer una auditoría completa de todas las administraciones públicas. Reducir de forma profunda los gastos de la Administración Pública. Para compensar una gran bajada de impuestos, recortar todos los gastos innecesarios de la Administración hasta dejar solo lo mínimo imprescindible.

**Cita:** Auditoría integral de las administraciones y reducción radical de los gastos de la Administración Pública. Para compensar la bajada masiva de impuestos, se recortarán todos los gastos superfluos de la Administración hasta el mínimo imprescindible.

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_8a2f92d911f3d4129552728b`.

### 49. VOX — Medio Ambiente

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Llevar a cabo los proyectos nucleares que sean viables lo antes posible.

**Cita:** Se llevarán a cabo aquellos proyectos que sean viables con la mayor brevedad posible.

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_6666ba4ba2f4892d9f33fd9a`.

### 50. VOX — Otros

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Modificar o derogar las normas que pudieran dificultar la aplicación plena y efectiva del principio de prioridad nacional.

**Cita:** Modificación o derogación de cuantas normativas pudieran dificultar la consecución plena y efectiva del principio de prioridad nacional.

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_5cfd98107e9de035e3f63b86`.

### 51. VOX — Pensiones

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Que el Estado financie la cotización a la Seguridad Social de los españoles que se dedican al cuidado de sus hijos.

**Cita:** Cotización a la Seguridad Social financiada por el Estado para los españoles dedicados al cuidado de sus hijos

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_15c987e2f0408b0d79aee2b5`.

### 52. VOX — Sanidad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Poner en marcha un programa para que vuelvan a España los sanitarios españoles que trabajan en el extranjero.

**Cita:** un programa de retorno de sanitarios españoles que trabajan en el extranjero

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_2563127f185773c5e99166fa`.

### 53. VOX — Seguridad

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Bajar la edad a partir de la cual un menor responde penalmente por sus actos. Además, plantear quitar la inimputabilidad (que un menor no responda penalmente) en ciertos delitos violentos, como los homicidios o las agresiones sexuales.

**Cita:** Reducción de la edad de responsabilidad penal del menor y plantear la eliminación de inimputabilidad para ciertos delitos violentos como los homicidios o las agresiones sexuales.

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_548040373f351e6de9bec693`.

### 54. VOX — Vivienda

**Resultado:** sin problema evidente. La cita y el fragmento disponible respaldan la formulación general de la medida.

**Explicación:** Reforzar el servicio de inspección de pisos turísticos ilegales.

**Cita:** refuerzo del servicio de inspección de pisos turísticos ilegales

**Fuente:** Programa-completo-A5-1.pdf. **ID:** `prop_7e402200be15156462b32094`.
