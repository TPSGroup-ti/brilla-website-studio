from __future__ import annotations

from datetime import datetime, timezone
from threading import RLock
from uuid import uuid4

ALLOWED_TARGETS = {"railway", "render", "vercel"}
ALLOWED_FRAMEWORKS = {"nextjs", "react", "vite", "astro", "fastapi", "static"}

class ProjectValidationError(ValueError):
    pass

class ProjectRegistry:
    """Isolated in-memory registry for the Studio MVP; no existing Brilla DB writes."""
    def __init__(self):
        self._projects: dict[str, dict] = {}
        self._lock = RLock()

    def create(self, data: dict) -> dict:
        name = str(data.get("name", "")).strip()
        if not name:
            raise ProjectValidationError("Project name is required")
        if len(name) > 80:
            raise ProjectValidationError("Project name must be 80 characters or fewer")
        framework = str(data.get("framework", "nextjs")).lower()
        if framework not in ALLOWED_FRAMEWORKS:
            raise ProjectValidationError("Unsupported framework")
        target = str(data.get("target", "vercel")).lower()
        if target not in ALLOWED_TARGETS:
            raise ProjectValidationError("Unsupported deployment target")
        now = datetime.now(timezone.utc).isoformat()
        project = {
            "id": str(uuid4()),
            "name": name,
            "framework": framework,
            "target": target,
            "status": "draft",
            "created_at": now,
        }
        with self._lock:
            self._projects[project["id"]] = project
        return dict(project)

    def list(self) -> list[dict]:
        with self._lock:
            return [dict(p) for p in sorted(self._projects.values(), key=lambda x: x["created_at"], reverse=True)]

    def providers(self) -> dict:
        # Values reflect the connector audit in the current ChatGPT session, not guessed credentials.
        return {
            "github": {"status": "not_connected", "detail": "No repositories or GitHub App installations are currently visible."},
            "railway": {"status": "available_for_connection", "detail": "Authenticated Railway workspace and projects were detected."},
            "render": {"status": "workspace_confirmation_required", "detail": "A workspace is visible; the user must confirm it before its services are inspected."},
            "vercel": {"status": "available_for_connection", "detail": "Authenticated Vercel team detected; no projects exist in that team yet."},
            "supabase": {"status": "existing_project_detected_not_linked", "detail": "An active Supabase project exists; this MVP does not modify it."},
        }
