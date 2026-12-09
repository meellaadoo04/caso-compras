# Entorno DEV. Uso (desde infra/terraform):
#   terraform init -backend-config=envs/dev/backend.hcl
#   terraform plan -var-file=envs/dev/dev.tfvars
#
# Aquí NO hay secretos: solo nombres y opciones. Los valores secretos viven en Key Vault.

entorno      = "dev"
ubicacion    = "westeurope"
sufijo_unico = "jw01"

# Primera creación: imagen de ejemplo de Microsoft (escucha en el puerto 80).
# Después de subir la imagen real al ACR, cambiar a:
#   imagen_contenedor = "<acr_login_server>/agente-compras:0.1.0"
#   puerto_contenedor = 8000
imagen_contenedor = "mcr.microsoft.com/k8se/quickstart:latest"
puerto_contenedor = 80
min_replicas      = 0
max_replicas      = 1

# Acceso a la fuente de datos mediante variables (la BD SQLite va dentro de la imagen).
# Con Databricks serían, por ejemplo: DATABRICKS_HOST, DATABRICKS_CATALOGO, DATABRICKS_ESQUEMA.
datos_entorno = {
  RUTA_BD = "/app/data/compras.db"
}

# En dev se usa el doble de pruebas del LLM: no necesita credenciales.
entorno_app = {
  LLM_PROVEEDOR = "doble"
}

# Sin secretos en dev.
secretos_app = {}

keyvault_proteccion_purga = false

tags = {
  responsable = "equipo-compras"
}
