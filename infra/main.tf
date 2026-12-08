data "azurerm_resource_group" "projet" {
  name = var.resource_group_name
}

resource "azurerm_container_app" "coffre" {
  name                         = var.app_name
  container_app_environment_id = var.container_app_environment_id
  resource_group_name          = data.azurerm_resource_group.projet.name
  revision_mode                = "Single"

  # Stored as a Container Apps secret, not as a plain environment value.
  secret {
    name  = "agents"
    value = var.agents
  }

  template {
    # Scale to zero when idle keeps the cost at 0 EUR. Documents live on the
    # container disk: they are lost when it restarts (accepted risk, see decisions.md).
    min_replicas = 0
    max_replicas = 1

    container {
      name   = "coffre"
      image  = var.image
      cpu    = 0.25
      memory = "0.5Gi"

      env {
        name        = "AGENTS"
        secret_name = "agents"
      }

      # ENABLE_DOCS is deliberately not set: /docs stays disabled in production.

      liveness_probe {
        transport = "HTTP"
        port      = 8000
        path      = "/health"
      }

      readiness_probe {
        transport = "HTTP"
        port      = 8000
        path      = "/health"
      }
    }
  }

  ingress {
    external_enabled           = true
    target_port                = 8000
    transport                  = "http"
    allow_insecure_connections = false # HTTP is redirected to HTTPS

    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  tags = {
    projet = "st2dso-2026"
    groupe = "4"
  }
}
