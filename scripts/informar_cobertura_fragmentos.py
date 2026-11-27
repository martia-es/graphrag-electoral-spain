"""Genera el informe de revisión del asistente de la muestra de fragmentos."""
import json
from pathlib import Path

data = json.loads(Path("cache/muestra-cobertura-fragmentos-20261127.json").read_text(encoding="utf-8"))
sample = data["muestra"]
expected = {
    3: "ProgramaFrenteAmplio_614", 6: "ProgramaFrenteAmplio_695", 10: "ProgramaFrenteAmplio_98",
    24: "PROGRAMAPSOE29N26_487", 43: "Castellano_391", 54: "Programa-completo-A5-1_96",
    57: "Programa-completo-A5-1_125",
}
if len(sample) != 60 or any(sample[n - 1]["id"] != chunk_id for n, chunk_id in expected.items()):
    raise SystemExit("La muestra cambió: hay que repetir la revisión antes de generar el informe.")

missing = {
    3: "No se ha encontrado en el fragmento ni en sus vecinos la medida de impulsar modelos de ciencia abierta y ciudadana. Sí se extrajeron las otras dos medidas del mismo texto.",
    6: "La continuación menciona revisar los umbrales de ofertas anormalmente bajas y penalizar las bajas temerarias. En el fragmento anterior aparece un nodo que dice solo «revisar los umbrales de ofertas»; no recoge la penalización ni completa el alcance.",
    10: "No hay propuestas enlazadas al fragmento ni a sus vecinos para la declaración obligatoria y automática de zonas tensionadas cuando se cumplan los parámetros, ni para la intervención estatal subsidiaria descrita a continuación.",
    24: "Se extrajo el compromiso 206, pero no se ha encontrado en el fragmento ni en sus vecinos el compromiso 207 de mejorar la protección social de las personas cuidadoras principales y estudiar la compensación por el impacto laboral. El texto está cortado entre fragmentos.",
    43: "Se extrajo la protección para huérfanos, pero no aparece en este fragmento ni en sus vecinos el compromiso de garantizar el reconocimiento de ayudas y derechos de víctimas en toda la UE. La ampliación temporal de subsidios queda cortada y su nodo vecino es impreciso.",
    54: "Se extrajo la representación de las selecciones; no se han encontrado en este fragmento ni en sus vecinos el compromiso relativo al deporte femenino ni el impulso de becas a deportistas. Las rebajas fiscales y el apoyo a clubes aparecen en el siguiente fragmento.",
    57: "La continuación completa la medida de garantizar la idoneidad, imparcialidad, competencia e independencia del Fiscal General del Estado. Los nodos del fragmento anterior no recogen esa medida.",
}

other = {
    1: "Problema de fidelidad: la fuente propone analizar la pertinencia de un sistema; el nodo lo convierte en crear el beneficio.",
    15: "Posible duplicación o solapamiento: un nodo amplio ya incluye el refuerzo obligatorio que otro nodo repite por separado.",
    21: "Posible falso positivo: el fragmento describe lo que el ministerio afirma haber impulsado, no formula aquí un nuevo compromiso.",
    23: "Posibles falsos positivos: el fragmento expresa objetivos generales sin concretar medidas, pero se guardaron tres propuestas.",
    25: "Falsos positivos de naturaleza temporal: los dos nodos describen logros ya realizados, aunque su texto lo reconoce.",
    33: "El siguiente fragmento recoge el fondo con el alcance del 100 %; el nodo de este fragmento es más genérico. La segmentación genera solapamiento potencial.",
    36: "El encabezado no tiene nodo propio, pero el fragmento siguiente sí contiene un nodo sobre el fondo permanente; no se cuenta como omisión.",
    39: "Es la continuación de una medida ya recogida en el fragmento anterior; no se cuenta como omisión.",
    42: "Posibles falsos positivos: se guardaron dos aspiraciones sin instrumentos concretos; el propio nodo indica que una de ellas no detalla medidas.",
    44: "Posibles falsos positivos: se guardaron tres orientaciones generales sin compromisos operativos concretos en el fragmento.",
}

lines = [
    "# Revisión de cobertura de fragmentos — 27 de noviembre de 2026", "",
    "## Método y límites", "",
    "Revisión realizada por el asistente sobre fragmentos indexados en Memgraph, sus propuestas enlazadas y, en los casos pertinentes, los fragmentos vecinos y sus propuestas. No es una validación humana independiente ni una revisión completa de los PDF.", "",
    "Se seleccionaron por hash reproducible cinco fragmentos con propuestas y cinco sin propuestas por partido: 60 en total, 30 de cada clase. La muestra fuerza el equilibrio entre clases y partidos, por lo que sus porcentajes no representan directamente la distribución del corpus. La búsqueda de medidas ausentes se limita al fragmento y a sus vecinos; una medida podría aparecer en otra parte del grafo.", "",
    f"En el conjunto hay {data['total_fragmentos']} fragmentos no vacíos: 2.982 con al menos un nodo de propuesta enlazado y 1.166 sin ninguno. Un fragmento sin nodos puede ser un índice, título, diagnóstico o continuación y no implica por sí mismo una omisión.", "",
    "## Resultado", "",
    "- En 7 de los 60 fragmentos revisados se observaron medidas concretas que no se encontraron en el fragmento ni en los vecinos examinados: tres del grupo sin nodos y cuatro del grupo con nodos. Algunos casos son medidas divididas entre fragmentos. Son candidatos a omisión, no demostración de ausencia en todo el grafo.",
    "- En seis fragmentos se observaron posibles falsos positivos o problemas de fidelidad: un estudio convertido en medida, hechos ya realizados y objetivos generales guardados como compromisos. Son observaciones independientes de las omisiones.",
    "- Un fragmento contiene un posible solapamiento entre un nodo amplio y otro más específico. No se ha fusionado ninguno.",
    "- Los demás fragmentos no presentan una omisión clara en esta revisión limitada; esto no demuestra que su extracción sea exhaustiva.", "",
    "## Qué corregir", "",
    "1. Procesar con una ventana de contexto que incluya fragmentos vecinos y mantener localizadores precisos de la cita; evitar que un corte suprima el sujeto o divida una medida.",
    "2. Distinguir compromisos futuros, estudios de viabilidad, objetivos generales y acciones ya realizadas antes de guardar el nodo.",
    "3. Evaluar cobertura con un conjunto de medidas anotadas independientemente en el documento completo y cotejarlas con todo el grafo, incluyendo equivalencias semánticas y solapamiento de fragmentos.",
    "4. Revisar los candidatos a omisión y los posibles duplicados antes de crear o fusionar nodos.", "",
    "## Casos revisados", "",
]

for i, row in enumerate(sample, 1):
    if i in missing:
        status, reason = "Posible omisión", missing[i]
    elif i in other:
        status, reason = "Observación", other[i]
    elif row["estrato"]["estado"] == "sin propuestas":
        status, reason = "Sin omisión evidente", "No se identifica una medida concreta independiente en el texto disponible; puede ser título, diagnóstico, portada o continuación."
    else:
        status, reason = "Sin omisión evidente", "Las medidas principales visibles están reflejadas en los nodos enlazados, según esta revisión limitada."
    lines += [f"### {i}. {row['partido']} — {row['estrato']['estado']}", "",
              f"**Resultado:** {status}. {reason}", "", f"**Fragmento:** {row['texto']}", "",
              "**Propuestas enlazadas:**"]
    lines += [f"- {p['texto']} (`{p['id']}`)" for p in row["propuestas"]] or ["- Ninguna."]
    lines += ["", f"**Fuente:** {row.get('fuente') or 'No disponible'} · **ID del fragmento:** `{row['id']}`.", ""]

report = Path("docs/revision-cobertura-fragmentos-2026-11-27.md")
report.write_text("\n".join(lines), encoding="utf-8")
print("Informe:", report, "casos:", len(sample), "posibles omisiones:", len(missing))
