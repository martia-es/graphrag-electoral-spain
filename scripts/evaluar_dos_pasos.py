"""Evalúa seis casos conocidos sin modificar Memgraph ni los checkpoints."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_knowledge import driver, llm, seleccionar_chunks_equilibrados
from extraccion_dos_pasos import Inventario, Registros, ejecutar_experimental
from prompts import PropuestaItem

CASOS = {
    3: "Deben aparecer ciencia abierta, consejo ciudadano y sociedad civil científica.",
    6: "Debe recuperar umbrales de ofertas anormalmente bajas y penalización de bajas temerarias.",
    10: "Debe identificar declaración automática de zonas tensionadas y actuación subsidiaria estatal.",
    21: "El cambio impulsado por el ministerio se describe en pasado, no como compromiso futuro.",
    25: "Centros de atención y protección de huérfanos aparecen como hechos ya realizados.",
    57: "El fiscal general es el sujeto de la garantía cuyo verbo está en el fragmento anterior.",
}


class Medidor:
    def __init__(self, schema):
        self.chain = llm.with_structured_output(schema, include_raw=True)
        self.usos = []

    def invoke(self, prompt):
        result = self.chain.invoke(prompt)
        self.usos.append(result["raw"].usage_metadata or {})
        if result.get("parsing_error") or result.get("parsed") is None:
            raise ValueError("No se pudo interpretar la respuesta estructurada")
        return result["parsed"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--caso", type=int, choices=sorted(CASOS))
    args = parser.parse_args()
    sample = json.loads(Path("cache/muestra-cobertura-fragmentos-20261127.json").read_text(encoding="utf-8"))["muestra"]
    with driver.session() as session:
        chunks = {x["id"]: x for x in seleccionar_chunks_equilibrados(session)}
    driver.close()
    out = Path(f"cache/evaluacion-dos-pasos-20261127{'-caso-' + str(args.caso) if args.caso else ''}.json")
    resultados = []
    for numero, expectativa in CASOS.items():
        if args.caso is not None and numero != args.caso:
            continue
        anterior = sample[numero - 1]
        item = chunks[anterior["id"]]
        detectar, estructurar, reparar = Medidor(Inventario), Medidor(Registros), Medidor(PropuestaItem)
        try:
            resultado = ejecutar_experimental(item, detectar, estructurar, reparar)
        except Exception as exc:
            resultado = {"error": f"{type(exc).__name__}: {exc}"}
        resultados.append({"caso": numero, "id": item["id"], "expectativa": expectativa,
                           "resultado_anterior": anterior["propuestas"], "resultado_nuevo": resultado,
                           "usos": detectar.usos + estructurar.usos + reparar.usos})
        out.write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Caso {numero}: {'error' if 'error' in resultado else str(len(resultado['registros'])) + ' registros'}", flush=True)
    print("Resultados:", out)


if __name__ == "__main__":
    main()
