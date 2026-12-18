#!/usr/bin/env bash
set -e
RG="cost-detective-test-rg"
LOCATION="eastus"

az group create --name "$RG" --location "$LOCATION"
az vm create --resource-group "$RG" --name "test-vm" \
  --image Ubuntu2204 --size Standard_D8s_v3 --generate-ssh-keys
az network public-ip create --resource-group "$RG" --name "unused-ip-01" --sku Standard
az sql server create --resource-group "$RG" --name "costdetective-sql-$(date +%s)" \
  --location "$LOCATION" --admin-user sqladmin --admin-password "P@ssw0rd1234!"
echo "Provisioned in $RG"