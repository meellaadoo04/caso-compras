# Entorno PRE. Uso (desde infra/terraform):
#   terraform init -backend-config=envs/pre/backend.hcl
#   terraform plan -var-file=envs/pre/pre.tfvars
#
# Mismo código que dev; solo cambian estos valores. Aquí NO hay secretos: solo nombres.

entorno      = "pre"
ubicacion    = "westeurope"
sufijo_unico = "jw01"

# Ver las instrucciones del archivo dev.tfvars para la primera creación con imagen de ejemplo.
imagen_contenedor = "mcr.microsoft.com/k8se/quickstart:latest"
puerto_contenedor = 80
min_replicas      = 1
max_replicas      = 3

datos_entorno = {
  RUTA_BD = "/app/data/compras.db"
}

# En pre se usa el modelo real. Los valores de ejemplo son ficticios.
entorno_app = {
  LLM_PROVEEDOR           = "azure_openai"
  AZURE_OPENAI_ENDPOINT   = "https://mi-openai-ficticio.openai.azure.com/"
  AZURE_OPENAI_DEPLOYMENT = "gpt-4o-mini"
}

# Secretos que la app lee de Key Vault: variable de entorno = nombre del secreto en Key Vault.
# El secreto "azure-openai-api-key" hay que crearlo en el Key Vault ANTES de crear la app
# (ver README, sección Terraform). Aquí solo está el NOMBRE, nunca el valor.
secretos_app = {
  AZURE_OPENAI_API_KEY = "azure-openai-api-key"
}

keyvault_proteccion_purga = true

tags = {
  responsable = "equipo-compras"
}
