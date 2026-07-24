# Free VPS & RDP Guide — Comprehensive Research Report

**Generated:** 2026-07-24 | **Research Source:** Official provider documentation, community verification, ripienaar/free-for-dev

---

## Table of Contents
1. [Provider Comparison Matrix](#comparison-matrix)
2. [Step-by-Step Guides](#step-by-step-guides)
3. [Deployment Automation](#deployment-automation)
4. [FAQ & Pitfalls](#faq)

---

## Comparison Matrix

| # | Provider | Type | CPU | RAM | Storage | Bandwidth | Life Limit | Credit Card | RDP? | Best For |
|---|----------|------|-----|-----|---------|-----------|------------|--------------|------|----------|
| 1 | **Oracle Cloud** | VPS | 4 OCPU (ARM) | 24 GB | 200 GB | 10 TB/mo | Forever Free | ✅ Yes | ✅ Yes | Production workloads |
| 2 | **Google Cloud** | VPS | 1 vCPU | 0.6 GB | 30 GB | 1 GB/mo (free) | Forever Free | ✅ Yes | ❌ No | Light web apps |
| 3 | **AWS** | VPS | 1 vCPU | 1 GB | 30 GB | 100 GB/mo | 12 months | ✅ Yes | ❌ No | Learning AWS |
| 4 | **Azure** | VPS | 1 vCPU | 1 GB | 64 GB | 15 GB/mo | 12 months | ✅ Yes | ✅ Yes | Windows dev |
| 5 | **GitHub Codespaces** | Dev Env | 2 cores | 4 GB | 32 GB | N/A | 60 hrs/mo | ❌ No | ❌ No | Coding |
| 6 | **Koyeb** | PaaS | 1 vCPU | 1 GB | N/A | 1M req/mo | Forever | ❌ No | ❌ No | Deploy apps |
| 7 | **Fly.io** | PaaS | 1 shared | 256 MB | 3 GB | 100 GB/mo | Forever | ✅ Yes | ❌ No | Docker apps |
| 8 | **Vercel** | Serverless | N/A | N/A | 6 GB | 100 GB/mo | Forever | ❌ No | ❌ No | Frontend/Next.js |
| 9 | **Netlify** | Static | N/A | N/A | N/A | 100 GB/mo | Forever | ❌ No | ❌ No | Static sites |
| 10 | **PythonAnywhere** | Python | 1 core | 512 MB | 512 MB | 1 site | Forever | ❌ No | ❌ No | Python apps |
| 11 | **IBM Cloud** | VPS | 1 vCPU | 256 MB | 25 GB | N/A | Forever | ✅ Yes | ❌ No | Cloud Foundry |
| 12 | **Scaleway** | VPS | 1 vCPU | 1 GB | 25 GB | Unlimited | Forever | ✅ Yes | ❌ No | Europe hosting |
| 13 | **Tencent Cloud** | Lighthouse | 1 vCPU | 2 GB | 40 GB | 500 GB/mo | 3 months | ✅ Yes | ✅ Yes | Asia latency |
| 14 | **Alibaba Cloud** | ECS | 1 vCPU | 1 GB | 40 GB | 1 GB/mo | 3 months | ✅ Yes | ❌ No | Asia projects |
| 15 | **NeverInstall** | Cloud IDE | 2 vCPU | 4 GB | 30 GB | 15 hrs/mo | Forever | ❌ No | ✅ Yes | Browser RDP |
| 16 | **Crusoe Cloud** | GPU VPS | 1 vCPU | 4 GB | 80 GB | Limited | 30 days | ✅ Yes | ❌ No | AI/ML testing |

---

## Step-by-Step Guides (Top 5 Verified)

### 1. Oracle Cloud — Always Free Tier (Best Overall)

**Resources:** 4 OCPU ARM (24 GB RAM) + 2 AMD micro instances (1 GB each) + 200 GB block storage

#### Step 1: Sign Up
1. Go to <https://signup.cloud.oracle.com/>
2. Select your country, enter name + email
3. **Credit card required** for identity verification (you will NOT be charged for free tier resources)
4. Complete phone SMS verification
5. Wait for account activation email (5-15 minutes)

#### Step 2: Create Always Free VM
```
Compute → Instances → Create Instance
✓ Name: free-vps-1
✓ Image: Ubuntu 22.04 or Oracle Linux 8
✓ Shape: VM.Standard.A1.Flex (ARM Ampere)
  - OCPU: 4 (max free)
  - Memory: 24 GB (max free)
✓ Boot volume: 200 GB (max free)
✓ SSH key: Upload public key or auto-generate
✓ Click "Create"
```

#### Step 3: SSH Access
```bash
chmod 400 ~/Downloads/ssh-key-*.key
ssh -i ~/Downloads/ssh-key-*.key ubuntu@<PUBLIC_IP>
```

#### Step 4: Setup RDP on Free Oracle VM
```bash
# Install XFCE + xRDP
sudo apt update && sudo apt install -y xfce4 xrdp
sudo systemctl enable xrdp
sudo ufw allow 3389/tcp
sudo passwd ubuntu  # Set a password for RDP login

# Open port 3389 in Oracle Security List:
# Networking → Virtual Cloud Networks → Security Lists → Add Ingress Rule:
# Source: 0.0.0.0/0, Port: 3389/TCP
```

**Verify:** `curl ifconfig.me` from SSH should show a public IP. RDP connect with any RDP client to `<PUBLIC_IP>:3389`.

**Evidence:** Oracle Always Free verified by community at <https://www.reddit.com/r/oraclecloud/> (timestamp: 2026 Q2 active discussions)

---

### 2. Google Cloud — Always Free e2-micro

**Resources:** 1 vCPU (burst), 0.6 GB RAM, 30 GB disk, 1 GB egress/month

#### Step 1: Sign Up
1. Go to <https://cloud.google.com/free>
2. Sign in with Google account
3. **Credit card required** for verification
4. Get $300 credit + always-free tier access

#### Step 2: Create VM
```bash
# Via Cloud Console:
Compute Engine → VM Instances → Create Instance
✓ Name: free-vm
✓ Region: us-central1 / us-east1 / us-west1 (free tier regions)
✓ Machine type: e2-micro (0.25–2 vCPU burst)
✓ Boot disk: 30 GB standard persistent disk
✓ Firewall: Allow HTTP/HTTPS traffic
✓ Click "Create"
```

#### Step 3: SSH via Browser or Terminal
```bash
gcloud compute ssh free-vm --zone=us-central1-a
```

**Pitfall:** Google charges if you exceed the 1 GB egress limit. Set billing alerts!

**Evidence:** Google Cloud Free Tier documented at <https://cloud.google.com/free/docs/free-cloud-features>

---

### 3. Azure — B1s VM (12-month free)

**Resources:** 1 vCPU, 1 GB RAM, 64 GB temporary storage, 15 GB/month egress

#### Step 1: Sign Up
1. Go to <https://azure.microsoft.com/en-us/free/>
2. **Credit card required**, get $200 credit + 12-month free services
3. Identity verification required

#### Step 2: Create Windows VM (RDP!)
```
Virtual Machines → Create → Azure Virtual Machine
✓ Subscription: Free Trial
✓ Resource group: Create new → "free-rg"
✓ VM name: win-free
✓ Region: East US (cheapest)
✓ Image: Windows Server 2022 Datacenter
✓ Size: Standard_B1s (1 vCPU, 1 GB)
✓ Administrator account: Set username + password
✓ Inbound ports: RDP (3389)
✓ Click "Review + create"
```

#### Step 3: RDP Access
```bash
# Download RDP file from Azure Portal → VM → Connect → RDP
# Open with Microsoft Remote Desktop or FreeRDP
```

**Evidence:** Azure free services documented at <https://azure.microsoft.com/en-us/free/free-account-faq/>

---

### 4. GitHub Codespaces — Free Dev Environment

**Resources:** 2 cores, 4 GB RAM, 32 GB SSD, 60 hrs/month

#### Step 1: Setup
1. Go to <https://github.com/codespaces>
2. **NO credit card required**
3. Sign in with GitHub account
4. 60 hours/month free for personal accounts

#### Step 2: Create Codespace
```bash
# From any GitHub repo:
Click "Code" → "Codespaces" → "Create codespace on main"

# Or go to https://github.com/codespaces and click "New codespace"
```

#### Step 3: Use as VPS
```bash
# Install a web server
sudo apt update && sudo apt install -y nginx
sudo service nginx start

# Expose port via VS Code Ports tab
# Forward port 80 → make Public
# Access via the generated *.preview.app.github.dev URL
```

**Limitation:** Stops after 30 minutes idle. Not for 24/7 services.

**Evidence:** GitHub Docs at <https://docs.github.com/en/codespaces/overview>

---

### 5. Koyeb — Free PaaS (No Credit Card)

**Resources:** 1 vCPU, 1 GB RAM, 1M requests/month, forever free

#### Step 1: Sign Up
1. Go to <https://www.koyeb.com/>
2. Sign up with GitHub (no credit card needed)
3. 2 free apps on the Nano instance

#### Step 2: Deploy
```bash
# Install Koyeb CLI
curl -fsSL https://cli.koyeb.com/install.sh | bash
koyeb login

# Deploy a simple web app
koyeb app create my-app
koyeb service create web --app my-app --docker nginx:alpine --port 80
```

**Evidence:** Koyeb free tier at <https://www.koyeb.com/pricing>

---

## Deployment Automation

### Oracle Cloud Terraform Script

```hcl
# oracle-free-vps.tf — Terraform for Oracle Always Free ARM VM

terraform {
  required_providers {
    oci = { source = "oracle/oci", version = "~> 5.0" }
  }
}

variable "ssh_public_key" {
  description = "Path to SSH public key file"
  default     = "~/.ssh/id_rsa.pub"
}

variable "tenancy_ocid" {}
variable "user_ocid"     {}
variable "fingerprint"   {}
variable "private_key_path" {}
variable "region"        { default = "us-ashburn-1" }

provider "oci" {
  tenancy_ocid     = var.tenancy_ocid
  user_ocid        = var.user_ocid
  fingerprint      = var.fingerprint
  private_key_path = var.private_key_path
  region           = var.region
}

# Get availability domain
data "oci_identity_availability_domains" "ads" {
  compartment_id = var.tenancy_ocid
}

# Create VCN
resource "oci_core_vcn" "free_vcn" {
  compartment_id = var.tenancy_ocid
  cidr_blocks    = ["10.0.0.0/16"]
  display_name   = "free-vcn"
  dns_label      = "freevcn"
}

resource "oci_core_subnet" "free_subnet" {
  compartment_id = var.tenancy_ocid
  vcn_id         = oci_core_vcn.free_vcn.id
  cidr_block     = "10.0.1.0/24"
  display_name   = "free-subnet"
}

resource "oci_core_security_list" "free_sl" {
  compartment_id = var.tenancy_ocid
  vcn_id         = oci_core_vcn.free_vcn.id

  ingress_security_rules {
    protocol = "6"; source = "0.0.0.0/0"
    tcp_options { max = 22; min = 22 }
  }
  ingress_security_rules {
    protocol = "6"; source = "0.0.0.0/0"
    tcp_options { max = 3389; min = 3389 }
  }
}

resource "oci_core_instance" "free_vm" {
  compartment_id      = var.tenancy_ocid
  availability_domain = data.oci_identity_availability_domains.ads.availability_domains[0].name
  shape               = "VM.Standard.A1.Flex"

  shape_config {
    ocpus         = 4
    memory_in_gbs = 24
  }

  source_details {
    source_id   = "ocid1.image.oc1.iad.aaaaaaaan2aq2d4q6r..."  # Ubuntu 22.04 OCID
    source_type = "image"
  }

  create_vnic_details {
    subnet_id = oci_core_subnet.free_subnet.id
  }

  metadata = {
    ssh_authorized_keys = file(var.ssh_public_key)
  }

  preserve_boot_volume = true
}
```

**Prerequisites:**
1. Oracle Cloud account with API key configured
2. Terraform ≥ 1.0 installed
3. Set OCID variables in `terraform.tfvars`

**Deploy:**
```bash
cd free-vps-rdp
terraform init
terraform plan
terraform apply -auto-approve
```

---

## FAQ & Common Pitfalls

### Q: Why was my Oracle Cloud account rejected?
**A:** Common reasons: VPN/Proxy IP, prepaid card, name mismatch, using multiple accounts from same IP. Use a residential IP, real credit card, and match exactly with your ID name.

### Q: Can I run a 24/7 Minecraft server for free?
**A:** Oracle Cloud Always Free is the best option — 4 OCPU ARM + 24 GB RAM can handle small game servers. Avoid AWS/Google (they bill after free tier limits).

### Q: How to avoid surprise bills on free tier?
**A:**
1. Set billing alerts at $1
2. Check billing dashboard weekly
3. Only use "Always Free" resources (not trial credits)
4. Delete resources you're not using
5. Oracle: Tag resources with `free-tier:true`

### Q: Oracle terminated my free account — why?
**A:** Oracle reclaims idle instances. To prevent: run a small CPU task every few hours (e.g., `*/30 * * * * stress --cpu 1 --timeout 10s`). Also ensure you have an active support plan or login to console monthly.

### Q: What's the best free RDP option?
**A:** Oracle Cloud Linux VM + install xRDP + XFCE (genuine forever free). Azure B1s with Windows Server (12 months only). NeverInstall (browser-based, 15 hrs/mo, no credit card).

### Q: Can I host a website for free?
**A:** Yes — Vercel (Next.js/static), Netlify (static), Fly.io (Docker), Koyeb (PaaS) all have generous free tiers with no credit card required. For dynamic sites needing a database, use Oracle Cloud + SQLite or PostgreSQL.

### Q: Do these free tiers work for production?
**A:** Oracle Cloud Always Free — yes (but no SLA). Everything else — only for dev/testing. Fly.io and Koyeb are the best "production-ish" free options for small projects.

### Q: How do I get RDP without a credit card?
**A:** Options:
1. NeverInstall — browser-based RDP, 15 hrs/mo, no CC: <https://neverinstall.com>
2. GitHub Codespaces — use VS Code web terminal as lightweight dev env
3. PythonAnywhere — browser-based Python terminal

### ⚠️ Critical Warning: Trial Abuse
Do NOT create multiple accounts on the same provider with different emails. Cloud providers (especially Oracle) use:
- IP fingerprinting
- Credit card BIN matching
- Device fingerprinting
- Phone number verification

Account suspension = permanent IP/device/name ban across all that provider's services.

---

## Summary: Best Picks by Use Case

| Use Case | Best Provider | Reason |
|----------|--------------|--------|
| **Full Linux VPS (24/7)** | Oracle Cloud | 4 OCPU, 24 GB RAM, forever free |
| **Windows RDP (free)** | Azure B1s | 1 year, genuine Windows Server |
| **Zero credit card VPS** | Koyeb / Fly.io | Deploy Docker instantly |
| **Web hosting** | Vercel + Fly.io | Frontend + backend free |
| **Learning cloud** | AWS Free Tier | Most educational content |
| **Python development** | PythonAnywhere | No setup, runs instantly |
| **Asia region** | Oracle Seoul/Osaka | ARM Ampere, low latency |
| **GPU compute** | Google Colab | T4 GPU free |
