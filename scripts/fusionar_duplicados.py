"""Fusiona propuestas duplicadas del mismo partido y fragmento de origen.

Por defecto es una ejecución en seco. Con --aplicar guarda antes un respaldo JSON y
traslada las aristas del duplicado a la propuesta superviviente.
Requiere cache/candidatos-reconciliacion.json (scripts/reconciliar_duplicados.py).
"""
import argparse
import json
from collections import defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path

from neo4j import GraphDatabase

RELACIONES_SIMETRICAS = ("COINCIDE_CON", "OPUESTA_A")


def componentes(grupos):
    """Une propuestas del mismo partido que comparten fragmento de origen."""
    padre, fuentes = {}, {}

    def raiz(x):
        while padre.setdefault(x, x) != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    for _, miembros in grupos:
        for m in miembros:
            fuentes[m["id"]] = set(m["fragmentos"])
            raiz(m["id"])
        for a, b in combinations(miembros, 2):
            if a["partido"] == b["partido"] and set(a["fragmentos"]) & set(b["fragmentos"]):
                padre[raiz(a["id"])] = raiz(b["id"])
    resultado = defaultdict(set)
    for x in list(padre):
        resultado[raiz(x)].add(x)
    return [sorted(ids) for ids in resultado.values() if len(ids) > 1]


def aristas(session, prop_id):
    return session.run("""
        MATCH (p:Propuesta {id: $id})-[r]-(x)
        RETURN type(r) AS tipo, properties(r) AS props, startNode(r) = p AS saliente,
               id(x) AS xid, x.id AS x_id, id(p) AS pid
    """, id=prop_id).data()


def respaldar(session, ruta):
    nodos = session.run("MATCH (n) WHERE n:Propuesta OR n:Afirmacion RETURN id(n) AS id, labels(n) AS etiquetas, properties(n) AS props").data()
    rels = session.run("""
        MATCH (a)-[r]->(b) WHERE a:Propuesta OR b:Propuesta OR a:Afirmacion OR b:Afirmacion
        RETURN id(a) AS origen, id(b) AS destino, type(r) AS tipo, properties(r) AS props
    """).data()
    ruta.write_text(json.dumps({"nodos": nodos, "relaciones": rels}, ensure_ascii=False), encoding="utf-8")
    return len(nodos), len(rels)


def existe(session, tipo, s_id, xid, saliente, props):
    if tipo in RELACIONES_SIMETRICAS:
        patron = "(s)-[r]-(x)"
    else:
        patron = "(s)-[r]->(x)" if saliente else "(s)<-[r]-(x)"
    filas = session.run(f"MATCH {patron} WHERE id(s) = $s AND id(x) = $x AND type(r) = $tipo RETURN properties(r) AS props",
                        s=s_id, x=xid, tipo=tipo).data()
    if tipo == "CITA_CONTEXTO":
        return any(f["props"] == props for f in filas)
    return bool(filas)


def fusionar(session, superviviente, duplicado, aplicar):
    sup_id = session.run("MATCH (p:Propuesta {id: $id}) RETURN id(p) AS i", id=superviviente).single()["i"]
    movidas = omitidas = 0
    for a in aristas(session, duplicado):
        if a["xid"] == sup_id or a["x_id"] == duplicado:
            omitidas += 1
            continue
        if existe(session, a["tipo"], sup_id, a["xid"], a["saliente"], a["props"]):
            omitidas += 1
            continue
        movidas += 1
        if aplicar:
            patron = "(s)-[r:%s]->(x)" if a["saliente"] else "(s)<-[r:%s]-(x)"
            session.run(f"MATCH (s), (x) WHERE id(s) = $s AND id(x) = $x CREATE {patron % a['tipo']} SET r = $props",
                        s=sup_id, x=a["xid"], props=a["props"])
    if aplicar:
        session.run("MATCH (p:Propuesta {id: $id}) DETACH DELETE p", id=duplicado)
    return movidas, omitidas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aplicar", action="store_true", help="Modifica el grafo (por defecto, ejecución en seco).")
    args = ap.parse_args()
    grupos = json.loads(Path("cache/candidatos-reconciliacion.json").read_text(encoding="utf-8"))
    comps = componentes(grupos)
    driver = GraphDatabase.driver("bolt://localhost:7687", auth=("", ""))
    try:
        with driver.session() as session:
            if args.aplicar:
                ruta = Path(f"cache/respaldo-antes-de-fusion-{datetime.now():%Y%m%d-%H%M}.json")
                n, r = respaldar(session, ruta)
                print(f"Respaldo: {ruta} ({n} nodos, {r} relaciones).")
            borradas = movidas = omitidas = 0
            for ids in comps:
                grado = {i: len(aristas(session, i)) for i in ids}
                superviviente = min(ids, key=lambda i: (-grado[i], i))
                for dup in ids:
                    if dup == superviviente:
                        continue
                    m, o = fusionar(session, superviviente, dup, args.aplicar)
                    borradas += 1
                    movidas += m
                    omitidas += o
            modo = "Fusionadas" if args.aplicar else "Se fusionarían"
            print(f"{len(comps)} componentes; {modo} {borradas} propuestas duplicadas; "
                  f"aristas trasladadas: {movidas}; omitidas (ya existían): {omitidas}.")
    finally:
        driver.close()


if __name__ == "__main__":
    main()
