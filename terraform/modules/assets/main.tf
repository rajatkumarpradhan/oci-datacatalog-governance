resource "oci_datacatalog_data_asset" "appdb" {
  catalog_id   = var.catalog_id
  display_name = "appdb"
  type_key     = "DATABASE"
  description  = "Application database registered for metadata harvesting"
}

resource "oci_datacatalog_connection" "appdb" {
  catalog_id     = var.catalog_id
  data_asset_key = oci_datacatalog_data_asset.appdb.key
  display_name   = "appdb-connection"
  type_key       = "ORACLE_ADB"
  properties = {
    username = var.db_user
  }
}
