"""Registra una revisión del asistente; no sustituye la validación humana."""
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from neo4j import GraphDatabase

SOURCE = Path("cache/revision-relaciones.json")
REPORT = Path("docs/revision-relaciones-2026-11-27.md")

# Los números corresponden al orden estable del archivo de evidencia exportado.
DESCARTADAS = {
    0: "Las medidas tratan condiciones distintas del IMV; las citas no demuestran oposición directa.",
    2: "La cita del PSOE se refiere a salud mental de personas mayores; la otra, a tiempos de espera generales.",
    3: "La primera medida se refiere a personas mayores y la segunda a policías; no prueban la misma medida.",
    8: "Una propuesta prioriza el acceso a vivienda pública de un colectivo; la otra habla de construir vivienda.",
    11: "Una aborda principios de los centros y la otra límites de jornada lectiva; comparten destinatario, no medida.",
    14: "La compra de productos forestales y la de productos agrarios sostenibles no son la misma medida.",
    18: "El PSOE describe una actuación ya realizada; Sumar plantea una medida futura.",
    21: "El PSOE enumera una actuación ya realizada y VOX propone una inspección futura.",
    34: "El PSOE describe ayudas ya aprobadas; la otra propuesta se refiere al acceso de socios de cooperativas.",
    45: "La cita de Frente Amplio procede de un índice; no acredita una medida concreta.",
    46: "La cita de Frente Amplio procede de un índice; no acredita una medida concreta.",
    47: "La cita de Frente Amplio procede de un índice; no acredita una medida concreta.",
    51: "Una propuesta se refiere a servicios veterinarios y la otra a productos; no son la misma reducción.",
    52: "El cumplimiento de tiempos de espera y la coordinación sanitaria son medidas distintas.",
    62: "El contexto del PP se refiere a violencia de género y el de VOX a corrupción; son unidades distintas.",
    68: "La cita de Frente Amplio procede de un índice; no acredita una medida concreta.",
    70: "El PSOE describe una renovación ya realizada y el PP propone rendición de cuentas futura.",
}
PARCIALES = {
    1: "Coinciden en limitar ratios de FP; Sumar no indica aquí el máximo que Podemos fija en 15.",
    4: "Ambos mencionan inquilinos y pequeños propietarios, pero las medidas concretas no son equivalentes.",
    7: "Coinciden en financiar la universidad pública; la cita del PSOE enuncia un objetivo general.",
    10: "Coinciden en fortalecer la sanidad pública; la propuesta del PSOE añade salud mental y jóvenes.",
    13: "Ambos plantean más progresividad en rentas altas; umbrales y escalas son distintos.",
    15: "Comparten atención psicológica pública y plazo; difieren población destinataria y detalle temporal.",
    16: "Comparten mantener el poder adquisitivo; Sumar añade reforma constitucional y otras garantías.",
    17: "Comparten autoconsumo y comunidades energéticas; una propuesta concreta ayudas y baterías.",
    19: "Ambos quieren elevar inversión educativa, con metas distintas: 6 % y 7 % del PIB.",
    20: "Coinciden en revalorizar con el IPC; Frente Amplio propone además blindaje constitucional.",
    23: "Comparten aumentar profesionales de salud mental; Sumar incluye escuelas.",
    26: "Comparten reducir la brecha de género en pensiones; las medidas y el alcance difieren.",
    30: "Comparten apoyo a ganadería extensiva; las formulaciones y medidas complementarias difieren.",
    31: "Comparten coordinación del Consejo Interterritorial; la primera añade participación comunitaria.",
    32: "Comparten facilitar la prevención forestal; las normas y medidas específicas difieren.",
    35: "Comparten reforzar psicología clínica en atención primaria; difieren otras medidas y alcance.",
    37: "Comparten vivienda pública, pero la primera añade financiación europea y límite de alquiler.",
    38: "Coinciden en avanzar hacia 35 horas; difieren alcance, pasos y objetivo final.",
    41: "Ambos proponen más inversión en ciencia, pero 2 % público y 3 % sin igual precisión no son metas equivalentes.",
    42: "Comparten impulsar renovables; Frente Amplio añade eliminar dependencia de combustibles fósiles.",
    43: "Comparten relevo generacional agrario; la primera añade colectivos y medidas de apoyo.",
    50: "Comparten objetivo de protección; el PP concreta la protección de hijos en planes de seguridad.",
    56: "Comparten eliminar penalizaciones; difiere el umbral de 40 años frente a más de 40.",
    57: "Comparten reducir penalizaciones; difieren el umbral y la condición de jubilación involuntaria.",
    59: "Comparten atender riesgos de sequías e inundaciones; las medidas y herramientas difieren.",
    60: "Comparten prioridad sectorial cuando es más favorable, con alcance y formulación distintos.",
    61: "Comparten reducir brechas salariales; la segunda medida se refiere al deporte profesional.",
    64: "Ambos mencionan 35 horas; Frente Amplio limita este paso al sector público y Sumar propone 2030.",
    67: "Comparten inspección de trabajo; una se refiere al hogar y los cuidados y otra a explotación general.",
    69: "Comparten limitar compra especulativa de fondos; Podemos añade la compra por extranjeros.",
    72: "Ambos quieren elevar inversión educativa; el 6 % mínimo y el objetivo del 7 % no son idénticos.",
}


def main():
    rows = json.loads(SOURCE.read_text(encoding="utf-8"))
    if len(rows) != 73:
        raise SystemExit("La cantidad de relaciones cambió; volver a exportar y revisar antes de aplicar.")
    if set(DESCARTADAS) & set(PARCIALES):
        raise SystemExit("Clasificaciones solapadas")
    counts = Counter()
    reviews = []
    for i, row in enumerate(rows):
        if i in DESCARTADAS:
            conclusion, reason = "no_sustentada", DESCARTADAS[i]
        elif i in PARCIALES:
            conclusion, reason = "coincidencia_parcial", PARCIALES[i]
        else:
            conclusion = "sustentada"
            reason = ("Las fuentes apoyan una oposición en el alcance de los beneficiarios." if row["tipo"] == "OPUESTA_A"
                      else "Las fuentes apoyan la coincidencia indicada, sin afirmar identidad total de los programas.")
        counts[conclusion] += 1
        reviews.append({**row, "numero": i + 1, "revision": conclusion, "razon": reason})

    driver = GraphDatabase.driver("bolt://localhost:7687", auth=("", ""))
    try:
        with driver.session() as session:
            def aplicar(tx):
                for row in reviews:
                    result = tx.run("""
                    MATCH (a:Propuesta {id: $id_a})-[r]->(b:Propuesta {id: $id_b})
                    WHERE type(r) = $tipo AND r.estado = 'pendiente_revision'
                    SET r.revision_asistente = $revision, r.motivo_revision = $razon,
                        r.fecha_revision_asistente = $fecha
                    RETURN count(r) AS n
                    """, id_a=row["id_a"], id_b=row["id_b"], tipo=row["tipo"],
                        revision=row["revision"], razon=row["razon"],
                        fecha=datetime.now(timezone.utc).isoformat()).single()
                    if result["n"] != 1:
                        raise RuntimeError(f"Relación {row['numero']} cambió o no es única; se cancela la revisión.")
            session.execute_write(aplicar)
    finally:
        driver.close()

    headings = {"sustentada": "Sustentada", "coincidencia_parcial": "Coincidencia parcial", "no_sustentada": "No sustentada"}
    lines = ["# Revisión de relaciones electorales", "", "Revisión del asistente sobre las citas y fragmentos disponibles. No equivale a validación humana ni jurídica. Las relaciones no sustentadas se conservan para auditoría y se excluyen de las vistas principales.", "", f"Resultado: {counts['sustentada']} sustentadas, {counts['coincidencia_parcial']} parciales y {counts['no_sustentada']} no sustentadas.", ""]
    for r in reviews:
        lines += [f"## {r['numero']}. {r['partido_a']} / {r['partido_b']} — {headings[r['revision']]}", "", f"**Tipo registrado:** {r['tipo']}. **Revisión:** {r['razon']}", "", f"- **{r['partido_a']}:** {r['texto_a']}", f"  - Cita: {r['cita_a'] or 'No disponible'}", f"- **{r['partido_b']}:** {r['texto_b']}", f"  - Cita: {r['cita_b'] or 'No disponible'}", "", f"Identificadores: `{r['id_a']}` / `{r['id_b']}`.", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("Revisión del asistente:", dict(counts), "Informe:", REPORT)


if __name__ == "__main__":
    main()
