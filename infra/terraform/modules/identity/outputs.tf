output "id" {
  description = "ID completo de la identidad (lo usan la app y Key Vault)."
  value       = azurerm_user_assigned_identity.this.id
}

output "principal_id" {
  description = "ID del principal en Entra ID (se usa para asignar roles RBAC)."
  value       = azurerm_user_assigned_identity.this.principal_id
}

output "client_id" {
  description = "Client ID de la identidad."
  value       = azurerm_user_assigned_identity.this.client_id
}
