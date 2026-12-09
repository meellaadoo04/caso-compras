# Backend remoto: el estado de Terraform se guarda en una cuenta de Azure Storage
# (compartido, con bloqueo y fuera del repositorio).
#
# Aquí el bloque está vacío a propósito ("configuración parcial"): los valores concretos
# están en envs/<entorno>/backend.hcl. Así dev y pre tienen estados separados:
#
#   terraform init -backend-config=envs/dev/backend.hcl
#
# La cuenta de almacenamiento del estado NO la crea este código (se crea una vez a mano
# o con un script de arranque). Para validar sin ella: terraform init -backend=false
terraform {
  backend "azurerm" {}
}
