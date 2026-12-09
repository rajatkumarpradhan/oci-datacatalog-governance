output "test_surface" {
  value = {
    statements  = length(oci_identity_policy.catalog_users.statements)
    scoped      = alltrue([for s in oci_identity_policy.catalog_users.statements : can(regex("in compartment id", s))])
    has_catalog = can(regex("data-catalogs", oci_identity_policy.catalog_users.statements[0]))
  }
}
