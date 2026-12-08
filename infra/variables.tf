variable "resource_group_name" {
  description = "Resource group of the project (the only place we may create resources)."
  type        = string
}

variable "container_app_environment_id" {
  description = "Shared Container Apps environment. It is read, never created."
  type        = string
}

variable "app_name" {
  description = "Application name. Must start with projet-g4- (names are unique in the shared environment)."
  type        = string
  default     = "projet-g4-coffre"

  validation {
    condition     = startswith(var.app_name, "projet-g4-")
    error_message = "The application name must start with projet-g4-."
  }
}

variable "image" {
  description = "Image to run, referenced by DIGEST (never by tag): registry/name@sha256:..."
  type        = string

  validation {
    condition     = can(regex("@sha256:[a-f0-9]{64}$", var.image))
    error_message = "The image must be referenced by digest (@sha256:<64 hex>), never by tag or latest."
  }
}

variable "agents" {
  description = "Authorized agents as 'name:sha256-fingerprint', comma separated. Fingerprints only, never the tokens."
  type        = string
  sensitive   = true
}
