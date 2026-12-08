package main

import rego.v1

# A valid configuration, shaped like the parsed Terraform code.
good := {"resource": {"azurerm_container_app": {"coffre": [{
	"ingress": [{"allow_insecure_connections": false, "external_enabled": true}],
	"template": [{
		"max_replicas": 1,
		"container": [{
			"image": "${var.image}",
			"cpu": 0.25,
			"env": [{"name": "AGENTS", "secret_name": "agents"}],
		}],
	}],
}]}}}

test_good_config_passes if count(deny) == 0 with input as good

test_r1_refuses_unlisted_type if {
	bad := {"resource": {"azurerm_linux_virtual_machine": {"vm": [{}]}}}
	some m in deny with input as bad
	startswith(m, "R1")
}

test_r2_refuses_http if {
	bad := json.patch(good, [{"op": "replace", "path": "/resource/azurerm_container_app/coffre/0/ingress/0/allow_insecure_connections", "value": true}])
	some m in deny with input as bad
	startswith(m, "R2")
}

test_r2_refuses_missing_attribute if {
	bad := json.patch(good, [{"op": "remove", "path": "/resource/azurerm_container_app/coffre/0/ingress/0/allow_insecure_connections"}])
	some m in deny with input as bad
	startswith(m, "R2")
}

test_r3_refuses_tag if {
	bad := json.patch(good, [{"op": "replace", "path": "/resource/azurerm_container_app/coffre/0/template/0/container/0/image", "value": "ghcr.io/x/y/coffre:latest"}])
	some m in deny with input as bad
	startswith(m, "R3")
}

test_r3_accepts_literal_digest if {
	ok := json.patch(good, [{"op": "replace", "path": "/resource/azurerm_container_app/coffre/0/template/0/container/0/image", "value": "ghcr.io/x/y/coffre@sha256:3b0dbc936e9411a721b7d23939e91acb8587a420c87d59e506def1713363b152"}])
	count(deny) == 0 with input as ok
}

test_r4_refuses_clear_text_secret if {
	bad := json.patch(good, [{"op": "replace", "path": "/resource/azurerm_container_app/coffre/0/template/0/container/0/env", "value": [{"name": "AGENTS", "value": "alice:abc"}]}])
	some m in deny with input as bad
	startswith(m, "R4")
}

test_r5_refuses_docs if {
	bad := json.patch(good, [{"op": "add", "path": "/resource/azurerm_container_app/coffre/0/template/0/container/0/env/-", "value": {"name": "ENABLE_DOCS", "value": "1"}}])
	some m in deny with input as bad
	startswith(m, "R5")
}

test_r6_refuses_too_many_replicas if {
	bad := json.patch(good, [{"op": "replace", "path": "/resource/azurerm_container_app/coffre/0/template/0/max_replicas", "value": 10}])
	some m in deny with input as bad
	startswith(m, "R6")
}

test_r6_refuses_big_cpu if {
	bad := json.patch(good, [{"op": "replace", "path": "/resource/azurerm_container_app/coffre/0/template/0/container/0/cpu", "value": 2}])
	some m in deny with input as bad
	startswith(m, "R6")
}

test_r7_refuses_public_storage if {
	bad := {"resource": {"azurerm_storage_account": {"docs": [{"allow_nested_items_to_be_public": true, "public_network_access_enabled": true}]}}}
	msgs := {m | some m in deny with input as bad; startswith(m, "R7")}
	count(msgs) == 2
}

test_r7_refuses_public_container if {
	bad := {"resource": {"azurerm_storage_container": {"docs": [{"container_access_type": "blob"}]}}}
	some m in deny with input as bad
	startswith(m, "R7")
}
