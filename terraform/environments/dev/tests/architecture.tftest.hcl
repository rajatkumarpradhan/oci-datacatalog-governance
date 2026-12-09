mock_provider "oci" {}

variables {
  region           = "ap-mumbai-1"
  tenancy_ocid     = "ocid1.tenancy.oc1..tftest"
  compartment_ocid = "ocid1.compartment.oc1..tftest"
  namespace        = "tftestns"
  catalog_dns_zone = "catalog.example.com"
  db_user          = "ADMIN"
  asset_uri        = "jdbc:oracle:thin:@appdb_high"
}

run "catalog_private_endpoint_attached" {
  command = apply
  assert {
    condition     = tonumber(module.catalog.test_surface.catalog_endpoints) == 1
    error_message = "catalog must attach exactly one private endpoint"
  }
  assert {
    condition     = module.catalog.test_surface.endpoint_dns == var.catalog_dns_zone
    error_message = "private endpoint must use the configured DNS zone"
  }
}

run "catalog_endpoint_on_private_subnet" {
  command = plan
  assert {
    condition     = module.network.test_surface.private_subnet && module.network.test_surface.no_public_ip
    error_message = "catalog endpoint must sit on a subnet with no internet ingress or public IPs"
  }
}

run "metastore_locations_set" {
  command = plan
  assert {
    condition     = can(regex("^oci://", module.catalog.test_surface.external_location)) && can(regex("^oci://", module.catalog.test_surface.managed_location))
    error_message = "metastore default table locations must point at Object Storage"
  }
}

run "bucket_is_private" {
  command = plan
  assert {
    condition     = module.storage.test_surface.access_type == "NoPublicAccess"
    error_message = "data lake bucket must be private"
  }
}

run "asset_registered_with_connection" {
  command = apply
  assert {
    condition     = module.assets.test_surface.asset_type == "DATABASE" && module.assets.test_surface.connection_type == "ORACLE_ADB"
    error_message = "database asset must be registered with an ADB connection"
  }
  assert {
    condition     = module.assets.test_surface.connection_asset && module.assets.test_surface.connection_user == var.db_user
    error_message = "connection must target the registered asset and use the configured user"
  }
}

run "no_credentials_in_properties" {
  command = apply
  assert {
    condition     = !contains(module.assets.test_surface.property_keys, "password")
    error_message = "connection properties must never carry a password"
  }
}

run "iam_scoped" {
  command = plan
  assert {
    condition     = tonumber(module.iam.test_surface.statements) == 4 && module.iam.test_surface.scoped && module.iam.test_surface.has_catalog
    error_message = "IAM policy must hold four scoped statements covering data-catalogs"
  }
}
