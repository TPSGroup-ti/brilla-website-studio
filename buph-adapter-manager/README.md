# BUPH Adapter Manager v1.0

Standalone adapter gateway for Brilla. This folder is isolated from the existing website application.

## Current scope
- Adapter registration by capability and priority.
- Discovery and health/status inspection.
- Bounded failover (maximum three attempts by default).
- No retry on authorization or validation errors.
- API key authentication for adapter/status/execute routes.
- Write requests require a separate approval key; writes remain disabled until configured.
- No provider adapters or credentials are preconfigured.

## Run locally
```bash
python -m pip install -r requirements.txt
export BUPH_API_KEY='generate-a-long-random-secret'
uvicorn buph.api:app --host 127.0.0.1 --port 8000
pytest -q
```

For write operations, separately set BUPH_WRITE_APPROVAL_KEY in the hosting provider's secret manager after establishing an approval process. Never put secrets in source control or chat.

## Railway
Create a separate Railway project/service and set the service root directory to `/buph-adapter-manager`. Configure BUPH_API_KEY in Railway Variables. Do not attach this service to an existing production service or database. The Railway account previously reported a free-plan resource limit; deployment must wait until capacity is available or a separately approved host is selected.

## Brilla integration
Brilla can call the authenticated API after deployment and after actual provider adapters are registered. This repository change alone does not connect Brilla to external providers. Keep the API private or behind authenticated ingress. Use sample data for initial tests.
