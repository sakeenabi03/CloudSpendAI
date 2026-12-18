# Infra

These scripts provision and tear down test Azure resources.
**Not required** if `USE_MOCK_AZURE_CLI=true` in `backend/.env`.

## Usage (only for live Azure mode)
```bash
az login
./provision.sh
# ... run analysis ...
./teardown.sh