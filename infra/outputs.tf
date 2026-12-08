output "url" {
  description = "Public address of the vault."
  value       = "https://${azurerm_container_app.coffre.ingress[0].fqdn}"
}

output "image" {
  description = "Image that is deployed (by digest)."
  value       = var.image
}
