terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

# La suscripción NO se escribe en el código: se toma de la variable de entorno
# ARM_SUBSCRIPTION_ID (o de "az login"). Así el mismo código sirve para cualquier suscripción.
provider "azurerm" {
  features {}
}
