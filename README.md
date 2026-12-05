# Brilla Website Studio

Independent, modular website-project studio. This repository is isolated from existing Brilla, RAG, MCP Bridge, AGI244, Railway projects, and Supabase schemas.

## Features

- Responsive Thai-language dashboard
- Create and list draft website projects
- Deployment-provider readiness surface for Railway, Render, and Vercel
- FastAPI backend with a health endpoint
- Docker packaging and Railway / Render manifests
- Deployment safety gates: production release requires explicit approval

## Repository layout

```text
app/                 FastAPI backend and project registry
static/              Dashboard HTML, CSS, and JavaScript
tests/               Automated tests
config/              Safe example configuration (no secrets)
docs/                Installation, API, and deployment guides
Dockerfile           Container build
railway.json         Railway deployment configuration
render.yaml          Render Blueprint configuration
```

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

Open http://127.0.0.1:8000. API docs are available at http://127.0.0.1:8000/docs.

## Test

```bash
python -m unittest discover -s tests -v
```

## Deployment

The repository contains a Dockerfile plus Railway and Render configuration. Configure provider credentials in the hosting provider's environment-variable manager; never commit secrets. Deploy to a preview/non-production environment first, verify the UI and `/health`, and require explicit approval before production promotion.

Vercel can be connected to this repository as a Git project after selecting the intended Vercel team and build settings.

## Isolation and security

- This repository does not modify existing Brilla, Vela, MCP Bridge, AGI244, or Supabase resources.
- Do not commit `.env`, API keys, access tokens, or service-role keys.
- Keep preview, test, and production environments separate.
- Do not expose backend credentials to browser code.
