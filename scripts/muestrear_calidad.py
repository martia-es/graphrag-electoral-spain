"""Extrae una muestra reproducible de propuestas por partido y tema para revisión."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://localhost:7687", auth=("", ""))
with driver.session() as s:
    rows = s.run("""
        MATCH (p:Propuesta)
        OPTIONAL MATCH (p)-[:SOBRE_TEMA]->(t:Tema)
        OPTIONAL MATCH (p)-[:EXTRAIDA_DE]->(c:Chunk)
        RETURN p.id AS id, p.partido AS partido, p.texto AS texto, p.cita AS cita, p.accion AS accion,
               p.modelo_extraccion AS modelo, collect(DISTINCT t.nombre) AS temas,
               collect(DISTINCT {id: c.id, texto: c.text, source: c.source, seccion: c.seccion}) AS fuentes
        ORDER BY p.id
    """).data()
driver.close()

grupos = defaultdict(list)
for p in rows:
    for tema in p["temas"] or ["Sin tema"]:
        grupos[(p["partido"] or "Sin partido", tema)].append(p)

seleccion, usados = [], set()
for (partido, tema), props in sorted(grupos.items()):
    orden = sorted(props, key=lambda p: hashlib.sha256(("calidad-20261127:" + p["id"]).encode()).hexdigest())
    item = next((p for p in orden if p["id"] not in usados), orden[0])
    usados.add(item["id"])
    seleccion.append({"estrato": {"partido": partido, "tema": tema, "total": len(props)}, **item})

def normalizar(s):
    return " ".join((s or "").split()).casefold()

duplicados = defaultdict(list)
for p in rows:
    if normalizar(p["cita"]):
        duplicados[(p["partido"], normalizar(p["cita"]))].append(p["id"])
duplicados = {str(k): v for k, v in duplicados.items() if len(v) > 1}
textos = defaultdict(list)
acciones = defaultdict(list)
for p in rows:
    if normalizar(p["texto"]):
        textos[(p["partido"], normalizar(p["texto"]))].append(p["id"])
    if normalizar(p["accion"]) and normalizar(p["cita"]):
        acciones[(p["partido"], normalizar(p["cita"]), normalizar(p["accion"]))].append(p["id"])
textos = {str(k): v for k, v in textos.items() if len(v) > 1}
acciones = {str(k): v for k, v in acciones.items() if len(v) > 1}
out = {"total_propuestas": len(rows), "total_estratos": len(grupos), "muestra": seleccion,
       "duplicados_cita_grupos": len(duplicados),
       "duplicados_cita_nodos": sum(len(v) for v in duplicados.values()),
       "duplicados_cita_excedentes": sum(len(v) - 1 for v in duplicados.values()),
       "sin_cita": sum(not normalizar(p["cita"]) for p in rows),
       "modelo": dict(Counter(p["modelo"] or "no_registrado" for p in rows)),
       "candidatos_duplicados": duplicados}
out["texto_identico_grupos"] = len(textos)
out["texto_identico_excedentes"] = sum(len(v) - 1 for v in textos.values())
out["cita_accion_igual_grupos"] = len(acciones)
out["cita_accion_igual_excedentes"] = sum(len(v) - 1 for v in acciones.values())
out["candidatos_texto_igual"] = textos
out["candidatos_cita_accion_igual"] = acciones
path = Path("cache/muestra-calidad-20261127.json")
path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("total:", len(rows), "estratos:", len(grupos), "muestra:", len(seleccion),
      "sin cita:", out["sin_cita"], "grupos con cita repetida:", len(duplicados),
      "nodos adicionales:", out["duplicados_cita_excedentes"])
print("Muestra guardada en", path)
print("texto idéntico:", len(textos), "grupos;", out["texto_identico_excedentes"], "nodos adicionales")
print("cita y acción idénticas:", len(acciones), "grupos;", out["cita_accion_igual_excedentes"], "nodos adicionales")
