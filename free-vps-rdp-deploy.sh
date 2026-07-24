#!/usr/bin/env bash
# ============================================================================
# free-vps-rdp-deploy.sh — Deploy free VPS on Oracle Cloud & Google Cloud
# ============================================================================
# Prerequisites:
#   1. Oracle Cloud account (signup: https://signup.cloud.oracle.com/)
#   2. Google Cloud account  (signup: https://cloud.google.com/free)
#   3. Terraform ≥ 1.0 installed
#   4. OCI CLI configured:  curl -sSL https://raw.githubusercontent.com/oracle/oci-cli/master/scripts/install/install.sh | bash
#   5. gcloud CLI configured: https://cloud.google.com/sdk/docs/install
#
# Usage:
#   bash free-vps-rdp-deploy.sh [oracle|google|all]
#
# Example:
#   bash free-vps-rdp-deploy.sh oracle   # Deploy Oracle Always Free VM
#   bash free-vps-rdp-deploy.sh google   # Deploy Google e2-micro VM
#   bash free-vps-rdp-deploy.sh all      # Deploy both
# ============================================================================

set -euo pipefail
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
log()  { echo -e "${GREEN}[✓]${NC} $1"; }
warn() { echo -e "${YELLOW}[!]${NC} $1"; }
err()  { echo -e "${RED}[✗]${NC} $1"; exit 1; }

TARGET="${1:-all}"
SSH_KEY="$HOME/.ssh/id_rsa"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo "=========================================="
echo "  Free VPS/RDP Auto-Deployer"
echo "  $TIMESTAMP"
echo "=========================================="
echo ""

# ── Check tools ──
check_cmd() { command -v "$1" &>/dev/null || warn "$1 not found — install it first"; }

# ── Oracle Cloud: Always Free ARM VM ──
deploy_oracle() {
  log "Deploying Oracle Cloud Always Free VM..."

  check_cmd "oci"

  # Generate SSH key if missing
  if [ ! -f "$SSH_KEY" ]; then
    log "Generating SSH key..."
    ssh-keygen -t rsa -b 4096 -f "$SSH_KEY" -N "" -q
  fi

  # Get compartment OCID (root compartment = tenancy OCID)
  TENANCY_OCID=$(grep tenancy ~/.oci/config 2>/dev/null | awk -F= '{print $2}' | xargs || echo "")
  if [ -z "$TENANCY_OCID" ]; then
    warn "OCI CLI not configured. Run: oci setup config"
    warn "Guide: https://docs.oracle.com/en-us/iaas/Content/API/Concepts/apisigningkey.htm"
    return 1
  fi

  # Create VM via OCI CLI (ARM Ampere A1 Flex — Always Free)
  log "Creating VM.Standard.A1.Flex (4 OCPU, 24 GB RAM)..."
  COMPARTMENT_ID="$TENANCY_OCID"
  AD=$(oci iam availability-domain list --compartment-id "$COMPARTMENT_ID" --query 'data[0].name' --raw-output 2>/dev/null || echo "1")

  # Get Ubuntu 22.04 image OCID
  IMAGE_ID=$(oci compute image list \
    --compartment-id "$COMPARTMENT_ID" \
    --operating-system "Canonical Ubuntu" \
    --operating-system-version "22.04" \
    --shape "VM.Standard.A1.Flex" \
    --sort-by TIMECREATED \
    --limit 1 \
    --query 'data[0].id' \
    --raw-output 2>/dev/null || echo "")

  if [ -z "$IMAGE_ID" ]; then
    warn "Could not auto-detect Ubuntu 22.04 image. Search manually:"
    warn "oci compute image list --compartment-id \$OCID --operating-system 'Canonical Ubuntu'"
    warn ""
    warn "Manual steps instead:"
    warn "1. Go to https://cloud.oracle.com/compute/instances/create"
    warn "2. Shape: VM.Standard.A1.Flex (4 OCPU, 24 GB RAM)"
    warn "3. Image: Ubuntu 22.04"
    warn "4. Boot volume: 200 GB"
    warn "5. Add SSH key: $(cat ${SSH_KEY}.pub)"
    return 1
  fi

  # Create VCN with subnet (if not exists)
  VCN_ID=$(oci network vcn list --compartment-id "$COMPARTMENT_ID" --query 'data[0].id' --raw-output 2>/dev/null || echo "")

  if [ -z "$VCN_ID" ]; then
    log "Creating VCN..."
    VCN_ID=$(oci network vcn create \
      --compartment-id "$COMPARTMENT_ID" \
      --cidr-block "10.0.0.0/16" \
      --display-name "free-vcp-${TIMESTAMP}" \
      --dns-label "freevcn" \
      --query 'data.id' --raw-output)

    SUBNET_ID=$(oci network subnet create \
      --compartment-id "$COMPARTMENT_ID" \
      --vcn-id "$VCN_ID" \
      --cidr-block "10.0.1.0/24" \
      --display-name "free-subnet" \
      --query 'data.id' --raw-output)

    # Security list — open SSH + RDP
    oci network security-list update \
      --security-list-id $(oci network security-list list --compartment-id "$COMPARTMENT_ID" --vcn-id "$VCN_ID" --query 'data[0].id' --raw-output) \
      --ingress-security-rules '[{"protocol":"6","source":"0.0.0.0/0","tcpOptions":{"destinationPortRange":{"min":22,"max":22}}}], [{"protocol":"6","source":"0.0.0.0/0","tcpOptions":{"destinationPortRange":{"min":3389,"max":3389}}}]' \
      --force 2>/dev/null || warn "Could not update security list (may need manual port opening)"
  else
    SUBNET_ID=$(oci network subnet list --compartment-id "$COMPARTMENT_ID" --vcn-id "$VCN_ID" --query 'data[0].id' --raw-output)
  fi

  # Launch the VM
  log "Launching VM (this takes ~2 min)..."
  INSTANCE=$(oci compute instance launch \
    --compartment-id "$COMPARTMENT_ID" \
    --availability-domain "$AD" \
    --display-name "free-vps-${TIMESTAMP}" \
    --shape "VM.Standard.A1.Flex" \
    --shape-config '{"ocpus":4,"memoryInGBs":24}' \
    --subnet-id "$SUBNET_ID" \
    --image-id "$IMAGE_ID" \
    --ssh-authorized-keys-file "${SSH_KEY}.pub" \
    --boot-volume-size-in-gbs 200 \
    --assign-public-ip true \
    --wait-for-state RUNNING \
    2>&1) || err "VM creation failed. Check Oracle Cloud console."

  PUBLIC_IP=$(echo "$INSTANCE" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['data']['public-ip'])" 2>/dev/null || echo "")
  if [ -n "$PUBLIC_IP" ]; then
    log "✅ Oracle VM Ready!"
    log "   Public IP: $PUBLIC_IP"
    log "   SSH: ssh -i $SSH_KEY ubuntu@$PUBLIC_IP"
    echo "oracle|$PUBLIC_IP|ssh -i $SSH_KEY ubuntu@$PUBLIC_IP" >> free-vps-rdp-instances.txt
  fi
}

# ── Google Cloud: Always Free e2-micro ──
deploy_google() {
  log "Deploying Google Cloud e2-micro VM..."

  check_cmd "gcloud"

  # Check if authenticated
  if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" 2>/dev/null | grep -q .; then
    warn "gcloud not authenticated. Run: gcloud auth login"
    return 1
  fi

  # Check/create project
  PROJECT=$(gcloud config get-value project 2>/dev/null || echo "")
  if [ -z "$PROJECT" ]; then
    warn "No GCP project set. Create one at: https://console.cloud.google.com/projectcreate"
    return 1
  fi

  VM_NAME="free-vm-${TIMESTAMP}"
  ZONE="us-central1-a"

  log "Creating $VM_NAME (e2-micro) in $ZONE..."

  gcloud compute instances create "$VM_NAME" \
    --project="$PROJECT" \
    --zone="$ZONE" \
    --machine-type=e2-micro \
    --boot-disk-size=30GB \
    --boot-disk-type=pd-standard \
    --image-family=ubuntu-2204-lts \
    --image-project=ubuntu-os-cloud \
    --tags=http-server,https-server \
    --quiet || err "GCP VM creation failed"

  EXTERNAL_IP=$(gcloud compute instances describe "$VM_NAME" --zone="$ZONE" --format="value(networkInterfaces[0].accessConfigs[0].natIP)")
  log "✅ Google Cloud VM Ready!"
  log "   Public IP: $EXTERNAL_IP"
  log "   SSH: gcloud compute ssh $VM_NAME --zone=$ZONE"
  echo "google|$EXTERNAL_IP|gcloud compute ssh $VM_NAME --zone=$ZONE" >> free-vps-rdp-instances.txt
}

# ── RDP Setup (post-VM) ──
setup_rdp() {
  local IP="$1"
  local KEY="${2:-$SSH_KEY}"
  log "Installing RDP on $IP..."

  ssh -i "$KEY" -o StrictHostKeyChecking=no ubuntu@"$IP" << 'RDPEOF'
    sudo apt update -qq
    sudo DEBIAN_FRONTEND=noninteractive apt install -y -qq xfce4 xfce4-goodies xrdp
    sudo systemctl enable xrdp
    sudo ufw allow 3389/tcp
    echo "ubuntu:FreeVPS2026!" | sudo chpasswd
    echo "✅ RDP ready — connect to this IP:3389 with user 'ubuntu' and password 'FreeVPS2026!'"
RDPEOF

  log "✅ RDP installed on $IP:3389 (user: ubuntu / pass: FreeVPS2026!)"
  log "⚠️  CHANGE THE PASSWORD IMMEDIATELY: ssh and run 'passwd ubuntu'"
}

# ── Main ──
mkdir -p "$HOME/.openclaw-autoclaw/workspace/free-vps-rdp"
cd "$HOME/.openclaw-autoclaw/workspace/free-vps-rdp"

case "$TARGET" in
  oracle) deploy_oracle ;;
  google) deploy_google ;;
  all)
    deploy_oracle || warn "Oracle deployment had issues — check logs"
    deploy_google || warn "Google deployment had issues — check logs"
    ;;
  *) err "Usage: bash $0 [oracle|google|all]" ;;
esac

echo ""
echo "=========================================="
echo "  Deployment complete!"
echo "  Log saved to: free-vps-rdp-instances.txt"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  Install RDP:  bash $0 rdp <IP>"
echo "  SSH Oracle:   $(grep oracle free-vps-rdp-instances.txt 2>/dev/null | cut -d'|' -f3 || echo 'see log')"
echo "  SSH Google:   $(grep google free-vps-rdp-instances.txt 2>/dev/null | cut -d'|' -f3 || echo 'see log')"
