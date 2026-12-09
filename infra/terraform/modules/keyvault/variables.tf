variable "nombre" {
  description = "Nombre del Key Vault (único en todo Azure, 3-24 caracteres)."
  type        = string
}

variable "ubicacion" {
  description = "Región de Azure."
  type        = string
}

variable "grupo_recursos" {
  description = "Grupo de recursos donde se crea."
  type        = string
}

variable "tenant_id" {
  description = "ID del tenant de Microsoft Entra ID."
  type        = string
}

variable "principal_id_lector" {
  description = "Principal (identidad) que podrá leer secretos."
  type        = string
}

variable "proteccion_purga" {
  description = "Activa la protección contra purga (una vez activada no se puede quitar)."
  type        = bool
  default     = false
}

variable "tags" {
  description = "Etiquetas."
  type        = map(string)
  default     = {}
}
