"""Publica la revisión manual del asistente de la muestra estratificada."""
import json
from collections import Counter
from pathlib import Path

data = json.loads(Path("cache/muestra-calidad-20261127.json").read_text(encoding="utf-8"))
sample = data["muestra"]
if len(sample) != 54 or len({p["id"] for p in sample}) != 54:
    raise SystemExit("La muestra cambió; es necesario revisarla antes de generar el informe.")
expected = {2: "prop_9cf656e67f42a0c640c4076c", 3: "prop_6aa6ced8fc0f74508a60b25c",
            19: "prop_91159fb794fdf2c9bd77baf7", 21: "prop_f8e2f528765fbdb02e41e279",
            27: "prop_a9a23e2fdf044f9b1254786c", 34: "prop_b61919031b51d4247344abec",
            45: "prop_2b8b3d1783be05823ba17dbf", 47: "prop_78b949ce54d33a6704afc93d"}
if any(sample[n - 1]["id"] != ident for n, ident in expected.items()):
    raise SystemExit("Cambió el orden de la muestra revisada; no se puede generar el informe.")

# Juicios revisados sobre cita y fragmento; el índice es el número del informe (1–54).
issues = {
    2: ("requiere contexto", "La explicación habla de «el programa» sin identificar el Plan Corresponsables; la fuente sí lo identifica."),
    3: ("fidelidad cuestionable", "La fuente trata de cómo computar el impuesto en el sistema de financiación autonómica; la explicación lo presenta como valoración de bienes para calcular el impuesto."),
    19: ("aspiración", "La fuente presenta la educación gratuita de 0 a 18 años como una aspiración, sin una medida concreta en el fragmento. El nodo empieza con «Garantizar»."),
    21: ("aspiración", "La fuente expresa un deseo genérico sobre contribución fiscal, sin una medida específica en este fragmento."),
    27: ("acción ya realizada", "La fuente dice «hemos introducido» un cambio; el nodo lo presenta como una actuación futura."),
    34: ("requiere contexto", "La explicación habla de «los tratamientos» sin identificar cuáles; el fragmento comienza a mitad de una idea."),
    45: ("fuente incompleta", "El fragmento empieza por «Estatal de Vivienda»; no permite comprobar por sí solo el nombre completo ni el verbo de creación."),
}
theme_notes = {
    2: "El Plan Corresponsables trata de cuidados y conciliación; Empleo es discutible como tema único.",
    47: "La medida es un plan de inversión territorial; el fragmento no menciona una política de empleo concreta.",
}

lines = [
    "# Revisión de calidad de propuestas — 27 de noviembre de 2026", "",
    "## Alcance y método", "",
    "Revisión del asistente, no validación humana. Se extrajeron 6.316 nodos Propuesta de Memgraph y se seleccionó una propuesta por cada combinación partido-tema presente: 54 estratos, nueve por cada uno de los seis partidos. Dentro de cada estrato se eligió de forma reproducible por un hash del identificador. Se cotejaron resumen, cita y fragmento enlazado; cuando el fragmento estaba cortado, se dejó constancia.", "",
    "La muestra tiene igual número de casos por estrato, no es proporcional al tamaño de cada grupo y no permite extrapolar directamente sus porcentajes al conjunto. Solo evalúa propuestas que llegaron al grafo: no mide propuestas omitidas por el extractor ni la calidad completa del PDF o sus páginas.", "",
    "## Resultado de la muestra", "",
    "- 47 de 54: no se detectó un problema claro de fidelidad o de naturaleza de la medida en la revisión del fragmento disponible. Esto no garantiza ausencia de errores.",
    "- 1 de 54: interpretación cuestionable de la fuente (caso 3).",
    "- 2 de 54: aspiraciones generales tratadas como propuestas (casos 19 y 21).",
    "- 1 de 54: acción descrita como ya realizada presentada como propuesta futura (caso 27).",
    "- 3 de 54: explicación o fuente insuficiente sin más contexto (casos 2, 34 y 45).",
    "- Las 54 citas de la muestra aparecen literalmente en al menos un fragmento asociado, normalizando espacios. Eso no garantiza que la explicación sea fiel al contexto.",
    "- Como observación independiente de la categoría anterior, hay dos asignaciones temáticas discutibles en la muestra (casos 2 y 47). La clasificación puede ser multidisciplinar; no se han cambiado sus temas automáticamente.", "",
    "## Duplicados: comprobación del conjunto", "",
    f"En los {data['total_propuestas']} nodos se detectaron {data['duplicados_cita_grupos']} grupos de una misma cita normalizada dentro del mismo partido ({data['duplicados_cita_excedentes']} nodos adicionales respecto a uno por grupo). Una cita igual no demuestra que haya duplicado: en los primeros cinco grupos revisados, las propuestas separan acciones diferentes de una misma frase, por lo que no deben fusionarse automáticamente.", "",
    f"Como señales más estrictas se encontraron {data['texto_identico_grupos']} grupo con texto idéntico normalizado por partido ({data['texto_identico_excedentes']} nodo adicional) y {data['cita_accion_igual_grupos']} grupos con cita y acción idénticas normalizadas por partido ({data['cita_accion_igual_excedentes']} nodos adicionales). Son candidatos para revisión, no un recuento de duplicados confirmados. Los identificadores y la muestra completa están en `cache/muestra-calidad-20261127.json`.", "",
    "## Qué hacer con los hallazgos", "",
    "1. Separar en el modelo medidas futuras, aspiraciones, hechos realizados y diagnósticos, con un estado de revisión y sin convertirlos automáticamente en compromisos.",
    "2. Recuperar contexto del fragmento anterior y siguiente cuando una cita quede cortada o contenga referencias ambiguas; validar la explicación contra ese contexto.",
    "3. Revisar los candidatos estrictos a duplicado por acción, fuente y alcance; conservar medidas diferentes aunque compartan cita.",
    "4. Incorporar una taxonomía más detallada y varias etiquetas por medida, con revisión humana cuando el tema sea dudoso.",
    "5. Evaluar cobertura con fragmentos originales anotados, incluidos los que produjeron cero propuestas: revisar solo nodos existentes no detecta omisiones.", "",
    "## Revisión individual", "",
]

counts = Counter()
for n, p in enumerate(sample, 1):
    estado, note = issues.get(n, ("sin problema evidente", "La cita y el fragmento disponible respaldan la formulación general de la medida."))
    counts[estado] += 1
    fuente = next((f.get("source") for f in p["fuentes"] if f.get("source")), "Fuente sin nombre")
    lines += [f"### {n}. {p['estrato']['partido']} — {p['estrato']['tema']}", "", f"**Resultado:** {estado}. {note}", "", f"**Explicación:** {p['texto']}", "", f"**Cita:** {p['cita'] or 'No disponible'}", "", f"**Fuente:** {fuente}. **ID:** `{p['id']}`."]
    if n in theme_notes:
        lines += ["", f"**Tema a revisar:** {theme_notes[n]}"]
    lines.append("")

report = Path("docs/revision-calidad-propuestas-2026-11-27.md")
report.write_text("\n".join(lines), encoding="utf-8")
print("Informe:", report, "Resultados:", dict(counts))
