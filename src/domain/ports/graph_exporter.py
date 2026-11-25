"""
Port: GraphExporter

Define el contrato para exportar los datos del grafo a distintos formatos.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Tuple, List


class GraphExporter(ABC):
    """Exporta el grafo de conocimiento a un formato de salida."""

    @abstractmethod
    def get_graph_data(self) -> Tuple[List[dict], List[dict], List[dict], List[dict], List[dict]]:
        """
        Devuelve (partidos, temas, propuestas, debates, entidades)
        listos para serializar o renderizar.
        """
        ...
