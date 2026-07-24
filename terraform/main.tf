# Oracle Cloud Always Free — Terraform Configuration
# Usage: terraform init && terraform plan && terraform apply

terraform {
  required_providers {
    oci = { source = "oracle/oci", version = "~> 5.0" }
  }
  required_version = ">= 1.0"
}

# ─── Variables (set in terraform.tfvars) ───
variable "tenancy_ocid" { description = "Your Oracle tenancy OCID" }
variable "user_ocid"     { description = "Your Oracle user OCID" }
variable "fingerprint"   { description = "API key fingerprint" }
variable "private_key_path" { description = "Path to API private key", default = "~/.oci/oci_api_key.pem" }
variable "region"        { description = "Oracle region", default = "us-ashburn-1" }
variable "ssh_public_key" { description = "SSH public key path", default = "~/.ssh/id_rsa.pub" }
variable "vm_name"       { description = "VM display name", default = "free-vps" }
variable "vm_ocpus"      { description = "ARM OCPU count (max 4 free)", default = 4 }
variable "vm_memory_gb"  { description = "ARM memory in GB (max 24 free)", default = 24 }
variable "boot_volume_gb" { description = "Boot volume size (max 200 free)", default = 200 }

# ─── Provider ───
provider "oci" {
  tenancy_ocid     = var.tenancy_ocid
  user_ocid        = var.user_ocid
  fingerprint      = var.fingerprint
  private_key_path = var.private_key_path
  region           = var.region
}

# ─── Availability Domain ───
data "oci_identity_availability_domains" "ads" {
  compartment_id = var.tenancy_ocid
}

# ─── Networking ───
resource "oci_core_vcn" "free_vcn" {
  compartment_id = var.tenancy_ocid
  cidr_blocks    = ["10.0.0.0/16"]
  display_name   = "free-vcn"
  dns_label      = "freevcn"
}

resource "oci_core_internet_gateway" "free_ig" {
  compartment_id = var.tenancy_ocid
  vcn_id         = oci_core_vcn.free_vcn.id
  display_name   = "free-ig"
}

resource "oci_core_default_route_table" "free_rt" {
  manage_default_resource_id = oci_core_vcn.free_vcn.default_route_table_id
  route_rules {
    destination       = "0.0.0.0/0"
    network_entity_id = oci_core_internet_gateway.free_ig.id
  }
}

resource "oci_core_subnet" "free_subnet" {
  compartment_id = var.tenancy_ocid
  vcn_id         = oci_core_vcn.free_vcn.id
  cidr_block     = "10.0.1.0/24"
  display_name   = "free-subnet"
  dns_label      = "freesubnet"
}

resource "oci_core_security_list" "free_sl" {
  compartment_id = var.tenancy_ocid
  vcn_id         = oci_core_vcn.free_vcn.id
  display_name   = "free-security-list"

  # SSH
  ingress_security_rules {
    protocol = "6"; source = "0.0.0.0/0"
    tcp_options { max = 22; min = 22 }
  }
  # RDP
  ingress_security_rules {
    protocol = "6"; source = "0.0.0.0/0"
    tcp_options { max = 3389; min = 3389 }
  }
  # HTTP
  ingress_security_rules {
    protocol = "6"; source = "0.0.0.0/0"
    tcp_options { max = 80; min = 80 }
  }
  # HTTPS
  ingress_security_rules {
    protocol = "6"; source = "0.0.0.0/0"
    tcp_options { max = 443; min = 443 }
  }

  egress_security_rules {
    protocol    = "all"
    destination = "0.0.0.0/0"
  }
}

# ─── Ubuntu 22.04 Image ───
data "oci_core_images" "ubuntu" {
  compartment_id           = var.tenancy_ocid
  operating_system         = "Canonical Ubuntu"
  operating_system_version = "22.04"
  shape                    = "VM.Standard.A1.Flex"
  sort_by                  = "TIMECREATED"
  sort_order               = "DESC"
}

# ─── ARM Ampere VM (Always Free) ───
resource "oci_core_instance" "free_vm" {
  compartment_id      = var.tenancy_ocid
  availability_domain = data.oci_identity_availability_domains.ads.availability_domains[0].name
  display_name        = var.vm_name
  shape               = "VM.Standard.A1.Flex"

  shape_config {
    ocpus         = var.vm_ocpus
    memory_in_gbs = var.vm_memory_gb
  }

  source_details {
    source_id   = data.oci_core_images.ubuntu.images[0].id
    source_type = "image"
  }

  create_vnic_details {
    subnet_id        = oci_core_subnet.free_subnet.id
    assign_public_ip = true
  }

  metadata = {
    ssh_authorized_keys = file(var.ssh_public_key)
  }

  agent_config {
    is_monitoring_disabled = false
  }

  preserve_boot_volume = true

  lifecycle {
    ignore_changes = [source_details]
  }
}

# ─── Outputs ───
output "public_ip" {
  description = "Public IP address of the VM"
  value       = oci_core_instance.free_vm.public_ip
}

output "ssh_command" {
  description = "SSH command to connect"
  value       = "ssh -i ${pathexpand(var.ssh_public_key)} ubuntu@${oci_core_instance.free_vm.public_ip}"
}

output "rdp_instructions" {
  description = "After VM creation, run: ssh -i KEY ubuntu@IP 'sudo apt install -y xfce4 xrdp && sudo systemctl enable xrdp'"
  value       = "RDP on port 3389 after installing xrdp"
}
