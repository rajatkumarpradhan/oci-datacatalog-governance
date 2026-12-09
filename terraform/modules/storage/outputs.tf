output "bucket_name" {
  value = oci_objectstorage_bucket.lake.name
}

output "test_surface" {
  value = {
    bucket_name = oci_objectstorage_bucket.lake.name
    access_type = oci_objectstorage_bucket.lake.access_type
  }
}
