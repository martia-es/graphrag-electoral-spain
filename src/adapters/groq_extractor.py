"""
Adapter: GroqKnowledgeExtractor

Extrae propuestas y relaciones ideológicas usando Groq (ChatGroq) con structured output.
Incluye gestión de rate limits y reintentos.
"""
from __future__ import annotations

import time
import re
from typing import List

from langchain_groq import ChatGroq

from domain.model import ExtraccionPropuestas, AnalisisRelaciones, PropuestaItem, RelacionItem
from domain.ports.knowledge_extractor import KnowledgeExtractor
from infrastructure.prompts import generar_prompt_extraccion_chunk, generar_prompt_analisis_relaciones


def _espera_limite(error: Exception) -> float | None:
    """Tiempo indicado por Groq para recuperar cuota, o 60 s si no consta."""
    if getattr(error, "status_code", None) != 429:
        return None
    match = re.search(
        r"try again in\s+(?:(\d+)h)?(?:(\d+)m)?(?:(\d+(?:\.\d+)?)s)?",
        str(error),
        re.I,
    )
    if not match or not any(match.groups()):
        return 60.0
    horas, minutos, segundos = match.groups()
    return max(1.0, int(horas or 0) * 3600 + int(minutos or 0) * 60 + float(segundos or 0) + 1)


class GroqKnowledgeExtractor(KnowledgeExtractor):
    """
    Usa ChatGroq con structured output para extraer propuestas y relaciones ideológicas.
    Gestiona reintentos y rate limits de la API de Groq.
    """

    def __init__(self, model_name: str = "openai/gpt-oss-120b", max_retries: int = 3) -> None:
        llm = ChatGroq(model_name=model_name, temperature=0)
        self._extractor = llm.with_structured_output(ExtraccionPropuestas)
        self._analyzer = llm.with_structured_output(AnalisisRelaciones)
        self._max_retries = max_retries

    def _invoke_with_retry(self, chain, prompt: str):
        """Invoca `chain` con gestión de rate limits y reintentos exponenciales."""
        intento = 0
        while True:
            try:
                return chain.invoke(prompt)
            except Exception as error:
                espera = _espera_limite(error)
                if espera is not None:
                    print(f"  Límite de Groq: esperando {espera:.0f} s antes de reintentar.", flush=True)
                    time.sleep(espera)
                    continue
                intento += 1
                if intento >= self._max_retries:
                    raise
                time.sleep(2 ** (intento - 1))

    def extract_propuestas(self, partido: str, text: str) -> List[PropuestaItem]:
        prompt = generar_prompt_extraccion_chunk(partido, text)
        result: ExtraccionPropuestas = self._invoke_with_retry(self._extractor, prompt)
        return result.propuestas

    def analyze_relations(self, tema: str, propuestas_formateadas: str) -> List[RelacionItem]:
        prompt = generar_prompt_analisis_relaciones(tema, propuestas_formateadas)
        result: AnalisisRelaciones = self._invoke_with_retry(self._analyzer, prompt)
        return result.relaciones
