# Módulo: identidad administrada asignada por el usuario (User-Assigned Managed Identity).
# Es el "usuario" con el que la aplicación se identifica ante Azure, sin contraseñas.
# Se crea ANTES que la app para poder darle permisos (RBAC) y luego asignársela.

resource "azurerm_user_assigned_identity" "this" {
  name                = var.nombre
  location            = var.ubicacion
  resource_group_name = var.grupo_recursos
  tags                = var.tags
}
