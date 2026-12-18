import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

def _use_mock() -> bool:
    return os.getenv("USE_MOCK_AZURE_CLI", "true").strip().lower() == "true"

MOCK_RESOURCES = [
    {
        "type": "Microsoft.Compute/virtualMachines",
        "name": "prod-vm-01",
        "location": "eastus",
        "sku": {"name": "Standard_D8s_v3"},
        "tags": {"environment": "production"}
    },
    {
        "type": "Microsoft.Sql/servers/databases",
        "name": "prod-sqldb",
        "location": "eastus",
        "sku": {"name": "Premium_P4"},
        "tags": {"environment": "production"}
    },
    {
        "type": "Microsoft.Network/publicIPAddresses",
        "name": "unused-ip-01",
        "location": "eastus",
        "sku": {"name": "Standard"},
        "tags": {}
    }
]

MOCK_RESOURCE_GROUPS = ["dev-rg", "prod-rg", "staging-rg"]


def _get_client():
    """Build a ResourceManagementClient. Only called in live mode."""
    from azure.identity import AzureCliCredential
    from azure.mgmt.resource import ResourceManagementClient

    subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
    if not subscription_id:
        raise RuntimeError(
            "AZURE_SUBSCRIPTION_ID is not set. "
            "Set it in backend/.env or set USE_MOCK_AZURE_CLI=true."
        )
    credential = AzureCliCredential()
    return ResourceManagementClient(credential, subscription_id)


def _list_rgs_sync() -> list[str]:
    client = _get_client()
    return [rg.name for rg in client.resource_groups.list()]


def _scan_resources_sync(resource_group: str) -> list[dict]:
    client = _get_client()
    resources = []
    for r in client.resources.list_by_resource_group(resource_group):
        sku_name = "unknown"
        if getattr(r, "sku", None) is not None:
            sku_name = getattr(r.sku, "name", None) or "unknown"
        resources.append({
            "type": r.type,
            "name": r.name,
            "location": r.location,
            "sku": {"name": sku_name},
            "tags": r.tags or {}
        })
    return resources


async def list_resource_groups() -> list[str]:
    if _use_mock():
        return MOCK_RESOURCE_GROUPS
    return await asyncio.to_thread(_list_rgs_sync)


async def scan_resources(resource_group: str) -> list[dict]:
    if _use_mock():
        await asyncio.sleep(1)  # simulate scan delay for WebSocket progress
        return MOCK_RESOURCES
    return await asyncio.to_thread(_scan_resources_sync, resource_group)