variable "proyecto" {
  description = "Nombre corto del proyecto. Se usa para construir los nombres de los recursos."
  type        = string
  default     = "compras"
}

variable "entorno" {
  description = "Entorno de despliegue (dev o pre)."
  type        = string

  validation {
    condition     = contains(["dev", "pre"], var.entorno)
    error_message = "El entorno debe ser dev o pre."
  }
}

variable "ubicacion" {
  description = "Región de Azure."
  type        = string
  default     = "westeurope"
}

variable "sufijo_unico" {
  description = "Texto corto (3-6 letras o números, en minúsculas) para que los nombres de Key Vault y ACR sean únicos en todo Azure."
  type        = string
}

variable "tags" {
  description = "Etiquetas que se ponen a todos los recursos."
  type        = map(string)
  default     = {}
}

# ---------------------------------------------------------------- aplicación

variable "imagen_contenedor" {
  description = "Imagen de contenedor de la API. La primera vez puede ser una imagen de ejemplo; después, la del ACR."
  type        = string
}

variable "puerto_contenedor" {
  description = "Puerto en el que escucha la API dentro del contenedor."
  type        = number
  default     = 8000
}

variable "cpu" {
  description = "CPU del contenedor (con 0.5 la memoria debe ser 1Gi)."
  type        = number
  default     = 0.5
}

variable "memoria" {
  description = "Memoria del contenedor."
  type        = string
  default     = "1Gi"
}

variable "min_replicas" {
  description = "Mínimo de réplicas (0 permite apagar la app cuando no se usa)."
  type        = number
  default     = 0
}

variable "max_replicas" {
  description = "Máximo de réplicas."
  type        = number
  default     = 2
}

# ---------------------------------------------------------------- datos y secretos

variable "datos_entorno" {
  description = "Variables de entorno para acceder a la fuente de datos (por ejemplo RUTA_BD). Nada de contraseñas aquí."
  type        = map(string)
  default     = {}
}

variable "entorno_app" {
  description = "Otras variables de entorno NO secretas de la app (por ejemplo LLM_PROVEEDOR)."
  type        = map(string)
  default     = {}
}

variable "secretos_app" {
  description = "Secretos que la app lee de Key Vault. Clave = nombre de la variable de entorno; valor = nombre del secreto en Key Vault. Solo nombres, nunca valores."
  type        = map(string)
  default     = {}
}

variable "keyvault_proteccion_purga" {
  description = "Protección contra purga del Key Vault. En dev se deja en false para poder borrar y recrear."
  type        = bool
  default     = false
}
