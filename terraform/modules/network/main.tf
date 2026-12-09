resource "oci_core_vcn" "governance" {
  compartment_id = var.compartment_ocid
  cidr_blocks    = ["10.46.0.0/16"]
  display_name   = "governance-vcn"
  dns_label      = "governance"
}

resource "oci_core_subnet" "private" {
  compartment_id             = var.compartment_ocid
  vcn_id                     = oci_core_vcn.governance.id
  cidr_block                 = "10.46.1.0/24"
  display_name               = "governance-private"
  dns_label                  = "private"
  prohibit_internet_ingress  = true
  prohibit_public_ip_on_vnic = true
}
