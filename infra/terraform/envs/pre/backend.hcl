# Configuración del backend remoto para PRE: mismo almacenamiento, distinto archivo de estado.
# Valores ficticios de ejemplo.
resource_group_name  = "rg-tfstate-compras"
storage_account_name = "sttfstatecompras01"
container_name       = "tfstate"
key                  = "compras-pre.tfstate"
use_azuread_auth     = true
