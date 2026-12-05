from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from app.registry import ProjectRegistry, ProjectValidationError

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="Brilla Website Studio", version="0.1.0", description="Modular website project and deployment control plane")
registry = ProjectRegistry()
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

class ProjectInput(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    framework: str = "nextjs"
    target: str = "vercel"

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.get("/health")
def health():
    return {"ok": True, "service": "brilla-website-studio", "version": "0.1.0"}

@app.get("/api/providers")
def providers():
    return registry.providers()

@app.get("/api/projects")
def projects():
    return {"projects": registry.list()}

@app.post("/api/projects", status_code=201)
def create_project(payload: ProjectInput):
    try:
        return registry.create(payload.model_dump())
    except ProjectValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
