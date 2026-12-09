resource "oci_identity_policy" "catalog_users" {
  compartment_id = var.tenancy_ocid
  name           = "data-catalog-governance-policy"
  description    = "Least-privilege metadata access for the governance catalog"
  statements = [
    "allow group data-stewards to use data-catalogs in compartment id ${var.compartment_ocid}",
    "allow group data-stewards to manage data-assets in compartment id ${var.compartment_ocid}",
    "allow group data-stewards to use connections in compartment id ${var.compartment_ocid}",
    "allow service datacatalog to read buckets in compartment id ${var.compartment_ocid}",
  ]
}
