resource "oci_objectstorage_bucket" "lake" {
  compartment_id = var.compartment_ocid
  namespace      = var.namespace
  name           = "governance-lake"
  access_type    = "NoPublicAccess"
  storage_tier   = "Standard"

  freeform_tags = {
    project = "oci-datacatalog-governance"
  }
}
