module "network" {
  source           = "../../modules/network"
  compartment_ocid = var.compartment_ocid
}

module "storage" {
  source           = "../../modules/storage"
  compartment_ocid = var.compartment_ocid
  namespace        = var.namespace
}

module "catalog" {
  source           = "../../modules/catalog"
  compartment_ocid = var.compartment_ocid
  subnet_id        = module.network.subnet_id
  dns_zone         = var.catalog_dns_zone
  bucket_name      = module.storage.bucket_name
  namespace        = var.namespace
}

module "assets" {
  source     = "../../modules/assets"
  catalog_id = module.catalog.catalog_id
  db_user    = var.db_user
  asset_uri  = var.asset_uri
}

module "iam" {
  source           = "../../modules/iam"
  compartment_ocid = var.compartment_ocid
  tenancy_ocid     = var.tenancy_ocid
}
