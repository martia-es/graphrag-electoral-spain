"""Compara extracción individual y agrupada en tres fragmentos reales del PSOE."""
import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from prompts import ExtraccionPropuestas, generar_prompt_extraccion_chunk
from extract_knowledge import cita_verificable, espera_limite


class ResultadoFragmento(BaseModel):
    id: str
    extraccion: ExtraccionPropuestas


class ResultadoAgrupado(BaseModel):
    fragmentos: list[ResultadoFragmento]


def esquema_estricto(schema):
    if isinstance(schema, dict):
        schema.pop("default", None)
        if schema.get("type") == "object":
            schema["additionalProperties"] = False
            schema["required"] = list(schema.get("properties", {}))
        for value in schema.values():
            esquema_estricto(value)
    elif isinstance(schema, list):
        for value in schema:
            esquema_estricto(value)
    return schema


def pedir(client, prompt, schema):
    while True:
        try:
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b", temperature=0,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_schema", "json_schema": {
                    "name": "resultado", "schema": esquema_estricto(schema.model_json_schema()), "strict": True}},
            )
            break
        except Exception as error:
            espera = espera_limite(error)
            if espera is None:
                raise
            print(f"Esperando {espera:.0f} segundos por límite de cuota.", flush=True)
            time.sleep(espera)
    return schema.model_validate_json(response.choices[0].message.content), response.usage.model_dump()


def main():
    load_dotenv()
    lines = Path("cache/markdown/PROGRAMAPSOE29N26.md").read_text(encoding="utf-8").splitlines()
    fragments = {str(i): next(line for line in lines if line.startswith(f"{i}. ")) for i in (425, 426, 431)}
    client = Groq(max_retries=0, timeout=60)
    prompt = generar_prompt_extraccion_chunk("PSOE", "") + "\nAnaliza cada fragmento por separado. Devuelve una entrada por cada ID y vincula cada cita solo a su fragmento:\n" + "\n".join(f"ID {k}: {v}" for k, v in fragments.items())
    resultado, usage = pedir(client, prompt, ResultadoAgrupado)
    grupos = {x.id: x.extraccion for x in resultado.fragmentos}
    print("AGRUPADO", json.dumps({"uso": usage, "resultado": resultado.model_dump()}, ensure_ascii=False), flush=True)
    for k, texto in fragments.items():
        if k not in grupos:
            print(f"FALTA ID {k}", flush=True)
        else:
            print(f"CITAS {k}: {sum(cita_verificable(p.cita, texto) for p in grupos[k].propuestas)}/{len(grupos[k].propuestas)} verificables", flush=True)
    for k, texto in fragments.items():
        resultado, usage = pedir(client, generar_prompt_extraccion_chunk("PSOE", texto), ExtraccionPropuestas)
        print("INDIVIDUAL", k, json.dumps({"uso": usage, "resultado": resultado.model_dump()}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
