#!/usr/bin/env bash
set -e
RG="cost-detective-test-rg"
az group delete --name "$RG" --yes --no-wait
echo "Deleting $RG in background..."