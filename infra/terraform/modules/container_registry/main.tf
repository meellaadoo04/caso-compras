# Módulo: Azure Container Registry (ACR).
# Almacén privado donde se sube la imagen de contenedor de la API.
# El acceso por usuario/contraseña ("admin") está desactivado: la app entra con su identidad.

resource "azurerm_container_registry" "this" {
  name                = var.nombre
  location            = var.ubicacion
  resource_group_name = var.grupo_recursos
  sku                 = "Basic"
  admin_enabled       = false
  tags                = var.tags
}

# Permiso mínimo: la identidad de la app solo puede DESCARGAR imágenes (AcrPull).
resource "azurerm_role_assignment" "descarga_imagenes" {
  scope                = azurerm_container_registry.this.id
  role_definition_name = "AcrPull"
  principal_id         = var.principal_id_lector
  principal_type       = "ServicePrincipal"
}
