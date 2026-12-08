terraform {
  # Exact versions: the same code gives the same result every time.
  required_version = "= 1.17.3"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 4.81.0"
    }
  }

  # The state lives in Azure Storage. Its location is given at `terraform init`
  # (-backend-config), and access is by identity (OIDC), never by a storage key.
  backend "azurerm" {}
}

provider "azurerm" {
  features {}

  # Authentication by OIDC: ARM_USE_OIDC, ARM_CLIENT_ID, ARM_TENANT_ID and
  # ARM_SUBSCRIPTION_ID are set by the pipeline. No secret anywhere.
  use_oidc = true

  # Our identity cannot register Azure resource providers at subscription level.
  resource_provider_registrations = "none"
}
