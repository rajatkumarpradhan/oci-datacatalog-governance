output "catalog_id" {
  value = oci_datacatalog_catalog.governance.id
}

output "test_surface" {
  value = {
    catalog_endpoints = length(oci_datacatalog_catalog.governance.attached_catalog_private_endpoints)
    endpoint_dns      = one(oci_datacatalog_catalog_private_endpoint.catalog.dns_zones)
    endpoint_subnet   = oci_datacatalog_catalog_private_endpoint.catalog.subnet_id
    external_location = oci_datacatalog_metastore.lake.default_external_table_location
    managed_location  = oci_datacatalog_metastore.lake.default_managed_table_location
  }
}
