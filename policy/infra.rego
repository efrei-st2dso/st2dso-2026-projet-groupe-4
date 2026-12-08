# Rules that refuse a dangerous infrastructure, evaluated by conftest on the Terraform code.
# A rule that denies blocks the pull request (see .github/workflows/infra.yml).
#
# Every rule is tested in infra_test.rego (one case that must pass, one that must be refused).
# If a new resource type is ever allowed in R1, its own safety rules must be added here first.
package main

import rego.v1

# One entry per resource block. In the parsed HCL a block is an array with one element.
resources contains {"type": t, "name": n, "body": b} if {
	some t, n
	b := input.resource[t][n][_]
}

# --- R1: allow-list of resource types ---------------------------------------------------
# Only what the project needs may be created. Anything else (virtual machine, gateway,
# premium service...) is refused, which also protects the shared budget.
allowed_types := {"azurerm_container_app"}

deny contains msg if {
	some r in resources
	not r.type in allowed_types
	msg := sprintf("R1: resource type %s is not allowed (%s.%s). Add it to the allow-list only together with its safety rules.", [r.type, r.type, r.name])
}

# --- R2: no clear-text HTTP -------------------------------------------------------------
# The attribute must be present AND explicitly false. Absent or true is refused.
deny contains msg if {
	some r in resources
	r.type == "azurerm_container_app"
	some ing in r.body.ingress
	not ing.allow_insecure_connections == false
	msg := sprintf("R2: %s.%s must set allow_insecure_connections = false (HTTPS only).", [r.type, r.name])
}

# --- R3: the image must be the verified digest ------------------------------------------
# Either the variable "image" (its validation only accepts @sha256:<64 hex>), or a literal digest.
digest_pattern := `@sha256:[a-f0-9]{64}$`

deny contains msg if {
	some r in resources
	r.type == "azurerm_container_app"
	some tpl in r.body.template
	some c in tpl.container
	not image_is_pinned(c.image)
	msg := sprintf("R3: %s.%s runs image %v: it must be var.image or a literal @sha256 digest, never a tag.", [r.type, r.name, c.image])
}

image_is_pinned(image) if image == "${var.image}"

image_is_pinned(image) if regex.match(digest_pattern, image)

# --- R4: no secret in clear text in the environment -------------------------------------
# A sensitive variable must come from a Container Apps secret (secret_name), never from "value".
sensitive_name := `(?i)(token|secret|password|passwd|key|credential|agents)`

deny contains msg if {
	some r in resources
	r.type == "azurerm_container_app"
	some tpl in r.body.template
	some c in tpl.container
	some e in c.env
	regex.match(sensitive_name, e.name)
	e.value
	msg := sprintf("R4: environment variable %s is set in clear text on %s.%s: use secret_name instead.", [e.name, r.type, r.name])
}

# --- R5: API documentation stays closed in production -----------------------------------
deny contains msg if {
	some r in resources
	r.type == "azurerm_container_app"
	some tpl in r.body.template
	some c in tpl.container
	some e in c.env
	e.name == "ENABLE_DOCS"
	msg := sprintf("R5: ENABLE_DOCS must not be set on %s.%s (the /docs page stays closed in production).", [r.type, r.name])
}

# --- R6: size and cost limits -----------------------------------------------------------
max_cpu := 0.5

max_replicas_allowed := 3

deny contains msg if {
	some r in resources
	r.type == "azurerm_container_app"
	some tpl in r.body.template
	tpl.max_replicas > max_replicas_allowed
	msg := sprintf("R6: %s.%s allows %v replicas, the limit is %v.", [r.type, r.name, tpl.max_replicas, max_replicas_allowed])
}

deny contains msg if {
	some r in resources
	r.type == "azurerm_container_app"
	some tpl in r.body.template
	some c in tpl.container
	c.cpu > max_cpu
	msg := sprintf("R6: %s.%s asks for %v vCPU, the limit is %v.", [r.type, r.name, c.cpu, max_cpu])
}

# --- R7: documents are never public, if a storage service is ever added -----------------
# Inactive today (R1 refuses storage). Ready for the day a storage account is allowed.
deny contains msg if {
	some r in resources
	r.type == "azurerm_storage_account"
	not r.body.allow_nested_items_to_be_public == false
	msg := sprintf("R7: %s.%s must set allow_nested_items_to_be_public = false.", [r.type, r.name])
}

deny contains msg if {
	some r in resources
	r.type == "azurerm_storage_account"
	not r.body.public_network_access_enabled == false
	msg := sprintf("R7: %s.%s must set public_network_access_enabled = false.", [r.type, r.name])
}

deny contains msg if {
	some r in resources
	r.type == "azurerm_storage_container"
	not r.body.container_access_type == "private"
	msg := sprintf("R7: %s.%s must set container_access_type = \"private\".", [r.type, r.name])
}
