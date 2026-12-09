variable "nombre" {
  description = "Nombre del ACR (único en Azure, solo letras minúsculas y números, 5-50 caracteres)."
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

variable "principal_id_lector" {
  description = "Principal (identidad) que podrá descargar imágenes."
  type        = string
}

variable "tags" {
  description = "Etiquetas."
  type        = map(string)
  default     = {}
}
