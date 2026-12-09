# Configuración del backend remoto para DEV (el estado se guarda en Azure Storage).
# La cuenta de almacenamiento se crea aparte, una sola vez; este código no la crea.
# Valores ficticios de ejemplo.
resource_group_name  = "rg-tfstate-compras"
storage_account_name = "sttfstatecompras01"
container_name       = "tfstate"
key                  = "compras-dev.tfstate"
use_azuread_auth     = true
