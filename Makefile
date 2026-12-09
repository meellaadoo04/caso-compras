# IMPORTANTE: las líneas de comandos de este archivo empiezan con un TABULADOR, no con espacios.
# Uso: make <objetivo>   (por ejemplo: make test)

PYTHON ?= python
TF_DIR = infra/terraform

.PHONY: install seed test run tf-fmt tf-validate docs

# Instala el proyecto y las dependencias de desarrollo (pytest, httpx)
install:
	$(PYTHON) -m pip install -e ".[dev]"

# Genera la base de datos ficticia en data/compras.db
seed:
	$(PYTHON) data/seed/generate_data.py

# Ejecuta todos los tests (no necesitan credenciales)
test:
	$(PYTHON) -m pytest -v

# Arranca la API en http://127.0.0.1:8000 (documentación en /docs). Antes: make seed
run:
	$(PYTHON) -m uvicorn agente.api:crear_app --factory --port 8000

# Da formato al código Terraform (modifica los archivos)
tf-fmt:
	terraform -chdir=$(TF_DIR) fmt -recursive

# Comprueba que el Terraform es válido. No hace falta cuenta de Azure, pero sí internet
# (descarga el proveedor azurerm). -backend=false evita usar el backend remoto.
tf-validate:
	terraform -chdir=$(TF_DIR) init -backend=false
	terraform -chdir=$(TF_DIR) validate

# Convierte la guía de funcionamiento (Markdown) a Word. Requiere: pip install -e ".[docs]"
docs:
	$(PYTHON) docs/md_a_docx.py
