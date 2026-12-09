# Imagen de la API para Azure Container Apps (ver README, sección Terraform).
# Se construye desde la raíz del proyecto:  docker build -t agente-compras:0.1.0 .
FROM python:3.12-slim

WORKDIR /app

# Código de la aplicación (con el extra "azure" para poder usar Azure OpenAI)
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir ".[azure]"

# Base de datos ficticia dentro de la imagen (solo para la demo; ver DECISIONES.md)
COPY data/seed ./data/seed
RUN python data/seed/generate_data.py /app/data/compras.db
ENV RUTA_BD=/app/data/compras.db

# Usuario sin privilegios: si alguien vulnera la app, no es administrador del contenedor
RUN useradd --no-create-home --shell /usr/sbin/nologin appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "agente.api:crear_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
