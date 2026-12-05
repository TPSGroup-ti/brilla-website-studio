# Deployment

The repository includes a Dockerfile, `railway.json`, and `render.yaml` as deployment starting points.

## Safety gates
1. Review environment variables and secrets in the hosting provider.
2. Deploy to a preview or non-production environment first.
3. Verify `/health` and the application UI.
4. Promote to production only after explicit approval.

The MVP does not automatically publish production releases. Vercel project linking and provider credentials must be configured separately. Do not reuse or modify existing Brilla, Vela, MCP Bridge, or other production services without explicit approval.
