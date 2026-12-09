resource "oci_datacatalog_catalog_private_endpoint" "catalog" {
  compartment_id = var.compartment_ocid
  subnet_id      = var.subnet_id
  dns_zones      = [var.dns_zone]

  freeform_tags = {
    project = "oci-datacatalog-governance"
  }
}

resource "oci_datacatalog_catalog" "governance" {
  compartment_id                     = var.compartment_ocid
  display_name                       = "governance-catalog"
  attached_catalog_private_endpoints = [oci_datacatalog_catalog_private_endpoint.catalog.id]

  freeform_tags = {
    project = "oci-datacatalog-governance"
  }
}

resource "oci_datacatalog_metastore" "lake" {
  compartment_id                  = var.compartment_ocid
  default_external_table_location = "oci://${var.bucket_name}@${var.namespace}/external/"
  default_managed_table_location  = "oci://${var.bucket_name}@${var.namespace}/managed/"

  freeform_tags = {
    project = "oci-datacatalog-governance"
  }
}
