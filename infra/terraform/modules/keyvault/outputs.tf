output "id" {
  description = "ID del Key Vault."
  value       = azurerm_key_vault.this.id
}

output "vault_uri" {
  description = "URL del Key Vault (termina en /)."
  value       = azurerm_key_vault.this.vault_uri
}
