# Brilla Website Studio

Independent, modular MVP for creating and tracking website projects. It is intentionally isolated from existing Brilla, RAG, MCP Bridge, AGI244, Railway projects, and Supabase schemas.

## Current scope

- Responsive dashboard UI
- Create and list draft website projects
- Provider connection audit surface
- Health endpoint (`/health`)
- FastAPI backend and Docker packaging
- Railway and Render deployment manifests
- Deployment approval stages documented in the UI; no automatic production release is performed by this MVP

## Run locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Test

```bash
python -m unittest discover -s tests -v
```

## Deployment readiness / blockers

- GitHub: repository and GitHub App installation were not visible in the current connected account. Connect/install the GitHub App and create or select a repository before enabling Git-based Railway/Render deployments.
- Railway: an authenticated workspace exists, but this package is not attached to a new Railway project yet. Creating cloud resources may incur usage charges.
- Render: workspace selection must be explicitly confirmed before inspecting or creating services.
- Vercel: a team is connected but currently has no projects. A project can be created after source and target are confirmed.
- Supabase: no schema or data is changed by this MVP. Use a new, isolated schema or separate project only after confirming requirements and pricing.

## Security

- Do not commit `.env` files or secrets.
- Store provider tokens only in the provider's encrypted environment-variable manager.
- Never expose Supabase service-role / secret keys to browser code.
- Keep preview, test, and production environments separate.
- Require a verified preview and explicit production approval before release.
