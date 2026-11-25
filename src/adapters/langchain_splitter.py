"""
Adapter: LangchainMarkdownSplitter

Divide texto Markdown en Chunks usando los splitters de LangChain:
  1. MarkdownHeaderTextSplitter  → divide por encabezados (#, ##, ###)
  2. RecursiveCharacterTextSplitter → subdivide los fragmentos grandes
"""
from __future__ import annotations

from typing import List

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from domain.model import Chunk
from domain.ports.text_splitter import TextSplitter


_HEADERS_TO_SPLIT_ON = [
    ("#", "Titulo"),
    ("##", "Seccion"),
    ("###", "Subseccion"),
]


class LangchainMarkdownSplitter(TextSplitter):
    """
    Divide Markdown en Chunks con metadatos de sección.
    Parámetros configurables por constructor para facilitar tests y ajustes.
    """

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50) -> None:
        self._md_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=_HEADERS_TO_SPLIT_ON,
            strip_headers=False,
        )
        self._text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    def split(self, text: str, doc_id: str, source: str, partido: str) -> List[Chunk]:
        md_splits = self._md_splitter.split_text(text)
        lc_chunks = self._text_splitter.split_documents(md_splits)

        chunks: List[Chunk] = []
        for idx, lc_doc in enumerate(lc_chunks):
            meta = lc_doc.metadata
            chunk_id = f"{doc_id}_{idx}"
            chunks.append(
                Chunk(
                    id=chunk_id,
                    text=lc_doc.page_content,
                    partido=partido,
                    source=source,
                    doc_id=doc_id,
                    titulo=meta.get("Titulo", ""),
                    seccion=meta.get("Seccion", ""),
                    subseccion=meta.get("Subseccion", ""),
                    chunk_index=idx,
                )
            )
        return chunks
