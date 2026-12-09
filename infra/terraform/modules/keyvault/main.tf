# Módulo: Key Vault.
# Guarda los secretos. Este código NO crea ningún secreto ni contiene valores:
# los secretos se cargan aparte (portal, CLI o pipeline) y la app solo los referencia.
#
# Usamos RBAC (no "access policies") para dar permisos: es el modelo recomendado y
# permite el permiso mínimo "Key Vault Secrets User" (solo leer secretos).

# Nota: enable_rbac_authorization funciona en todas las versiones 4.x. Las más recientes
# lo marcan como obsoleto (aviso, no error) a favor de rbac_authorization_enabled.
resource "azurerm_key_vault" "this" {
  name                       = var.nombre
  location                   = var.ubicacion
  resource_group_name        = var.grupo_recursos
  tenant_id                  = var.tenant_id
  sku_name                   = "standard"
  enable_rbac_authorization  = true
  purge_protection_enabled   = var.proteccion_purga
  soft_delete_retention_days = 7
  tags                       = var.tags
}

# Permiso mínimo: la identidad de la app solo puede LEER secretos de este Key Vault.
resource "azurerm_role_assignment" "lector_secretos" {
  scope                = azurerm_key_vault.this.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = var.principal_id_lector
  principal_type       = "ServicePrincipal"
}
