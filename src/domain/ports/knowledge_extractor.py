"""
Port: KnowledgeExtractor

Define el contrato para extraer propuestas y relaciones ideológicas
usando un LLM u otro mecanismo.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from domain.model import PropuestaItem, RelacionItem


class KnowledgeExtractor(ABC):
    """Extrae propuestas y relaciones ideológicas a partir de texto."""

    @abstractmethod
    def extract_propuestas(self, partido: str, text: str) -> List[PropuestaItem]:
        """
        Analiza `text` (fragmento del programa de `partido`) y devuelve
        la lista de propuestas detectadas como `PropuestaItem`.
        Devuelve lista vacía si no hay medidas identificables.
        """
        ...

    @abstractmethod
    def analyze_relations(
        self,
        tema: str,
        propuestas_formateadas: str,
    ) -> List[RelacionItem]:
        """
        Detecta coincidencias y contradicciones entre propuestas de distintos partidos
        sobre `tema` a partir de la lista formateada como texto.
        """
        ...
