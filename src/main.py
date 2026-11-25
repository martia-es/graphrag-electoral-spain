import os
from pathlib import Path
from dotenv import load_dotenv
from docling.document_converter import DocumentConverter
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

from memgraph_store import MemgraphStore
from extract_knowledge import ejecutar_pipeline_semantico, driver as semantic_driver

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
docs_path = BASE_DIR / "docs"
cache_md_path = BASE_DIR / "cache" / "markdown"
cache_md_path.mkdir(parents=True, exist_ok=True)

# 1. Configurar Modelos
print("=" * 60)
print("🚀 GRAPHRAG ELECTORAL - PIPELINE INTEGRAL DE INDEXACIÓN")
print("=" * 60)

print("\n1. Cargando modelo de embeddings BAAI/bge-m3 (local, 1024 dims)...")
embedding_model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3",
    model_kwargs={"device": "cpu"}
)

print("\n3. Conectando a Memgraph y configurando esquemas...")
store = MemgraphStore(
    uri=os.getenv("MEMGRAPH_URI", "bolt://localhost:7687"),
    auth=("", ""),
    embeddings=embedding_model,
    index_name="chunk_index",
    dimension=1024,
)

# Splitters
headers_to_split_on = [
    ("#", "Titulo"),
    ("##", "Seccion"),
    ("###", "Subseccion"),
]
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on,
    strip_headers=False
)
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

converter = DocumentConverter()

def identificar_partido(filename: str) -> str:
    name_lower = filename.lower()
    if "pp" in name_lower:
        return "PP"
    elif "psoe" in name_lower:
        return "PSOE"
    elif "frenteamplio" in name_lower:
        return "Frente Amplio"
    elif "completo-a5" in name_lower:
        return "VOX"
    elif "paz-casa-y-trabajo" in name_lower:
        return "Podemos"
    elif "castellano" in name_lower:
        return "Sumar"
    return filename.replace(".pdf", "")

# 4. Procesar e Indexar Documentos (PDF -> Markdown -> Chunks -> Embeddings -> Memgraph)
print("\n" + "=" * 60)
print("📚 FASE 1: INGESTA, CHUNKING Y GRAFO DOCUMENTAL / VECTORIAL")
print("=" * 60)

all_chunks = []
pdf_files = sorted(list(docs_path.glob("*.pdf")))

for pdf_file in pdf_files:
    partido = identificar_partido(pdf_file.name)
    cached_md = cache_md_path / f"{pdf_file.stem}.md"

    if cached_md.exists():
        print(f"\n[Caché] Cargando markdown previo: {pdf_file.name} ({partido})")
        markdown_text = cached_md.read_text(encoding="utf-8")
    else:
        print(f"\n[Docling] Convirtiendo PDF: {pdf_file.name} ({partido})...")
        result = converter.convert(pdf_file)
        markdown_text = result.document.export_to_markdown()
        cached_md.write_text(markdown_text, encoding="utf-8")

    # Split por encabezados y recursivo
    md_header_splits = markdown_splitter.split_text(markdown_text)
    chunks_doc = text_splitter.split_documents(md_header_splits)

    # Asignar metadatos estructurados
    for idx, chunk in enumerate(chunks_doc):
        chunk.metadata["doc_id"] = pdf_file.stem
        chunk.metadata["source"] = pdf_file.name
        chunk.metadata["partido"] = partido
        chunk.metadata["chunk_id"] = f"{pdf_file.stem}_{idx}"
        chunk.metadata["chunk_index"] = idx

    print(f"  -> {len(chunks_doc)} chunks generados para {partido}")
    print(f"  -> Calculando embeddings e indexando en Memgraph...")
    store.add_documents(chunks_doc, batch_size=64)
    all_chunks.extend(chunks_doc)

print(f"\n✓ Fase 1 completada: {len(all_chunks)} chunks indexados con vectores en Memgraph.")

# 5. El mismo extractor integral que el comando independiente.
print("\n🧠 FASE 2: EXTRACCIÓN DE TODOS LOS FRAGMENTOS INDEXADOS")
try:
    resultado = ejecutar_pipeline_semantico()
finally:
    semantic_driver.close()
    store.close()

if resultado["fallidos"]:
    raise SystemExit("Extracción incompleta: revise los fragmentos fallidos y vuelva a ejecutar.")
