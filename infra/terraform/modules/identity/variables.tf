variable "nombre" {
  description = "Nombre de la identidad."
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

variable "tags" {
  description = "Etiquetas."
  type        = map(string)
  default     = {}
}
