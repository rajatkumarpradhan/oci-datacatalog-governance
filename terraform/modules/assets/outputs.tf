output "data_asset_key" {
  value = oci_datacatalog_data_asset.appdb.key
}

output "test_surface" {
  value = {
    asset_type       = oci_datacatalog_data_asset.appdb.type_key
    connection_type  = oci_datacatalog_connection.appdb.type_key
    connection_asset = oci_datacatalog_connection.appdb.data_asset_key == oci_datacatalog_data_asset.appdb.key
    connection_user  = lookup(oci_datacatalog_connection.appdb.properties, "username", "")
    property_keys    = sort(keys(oci_datacatalog_connection.appdb.properties))
  }
}
