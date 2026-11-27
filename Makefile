PYTHON ?= .venv/bin/python
ESTADO ?= cache/generacion-grafo-v3.progreso
MAX_LOTES ?= 0

.PHONY: ayuda grafo grafo-semantico sitio web

ayuda:
	@printf '%s\n' 'make grafo: indexa los PDF y genera el grafo con progreso.' 'make grafo-semantico: procesa fragmentos ya indexados.' 'Opciones: ESTADO=... MAX_LOTES=0 (todos los pares candidatos) PYTHON=.venv/bin/python'

# Reanuda la extracción con el mismo ESTADO; no borra el grafo existente.
grafo:
	@"$(PYTHON)" -u src/main.py --estado "$(ESTADO)" --relaciones --max-lotes "$(MAX_LOTES)"

# Para documentos que ya están indexados en Memgraph.
grafo-semantico:
	@"$(PYTHON)" -u src/extract_knowledge.py --estado "$(ESTADO)" --relaciones --max-lotes "$(MAX_LOTES)"

# Exporta Memgraph a web/data (JSON estático) y sirve web/ sin backend.
sitio:
	@"$(PYTHON)" scripts/exportar_sitio_estatico.py

web:
	@cd web && "../$(PYTHON)" -m http.server 8010
