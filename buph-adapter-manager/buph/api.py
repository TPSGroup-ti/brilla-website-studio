"""Authenticated FastAPI gateway. No adapters are enabled until registered by the host."""
import os
import secrets
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .manager import AdapterManager

manager = AdapterManager(max_attempts=3)
app = FastAPI(title="BUPH Adapter Manager", version="1.0.0")


def require_api_key(authorization: str | None = Header(default=None)) -> None:
    expected = os.getenv("BUPH_API_KEY", "")
    if not expected:
        raise HTTPException(status_code=503, detail="BUPH_API_KEY is not configured")
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not secrets.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Invalid API credentials")


def require_write_approval(x_buph_approval: str | None = Header(default=None)) -> None:
    expected = os.getenv("BUPH_WRITE_APPROVAL_KEY", "")
    if not expected:
        raise HTTPException(status_code=403, detail="Write operations are disabled")
    if not x_buph_approval or not secrets.compare_digest(x_buph_approval, expected):
        raise HTTPException(status_code=403, detail="Explicit write approval required")


class ExecuteRequest(BaseModel):
    capability: str = Field(min_length=1, max_length=160)
    payload: dict[str, Any] = Field(default_factory=dict)
    write: bool = False


@app.get("/health")
def health() -> dict[str, str]:
    return {"ok": "true", "service": "buph-adapter-manager"}


@app.get("/v1/adapters", dependencies=[Depends(require_api_key)])
def adapters(capability: str | None = None) -> dict[str, Any]:
    return {"adapters": manager.discover(capability)}


@app.get("/v1/status", dependencies=[Depends(require_api_key)])
def status() -> dict[str, Any]:
    return manager.status()


@app.post("/v1/execute", dependencies=[Depends(require_api_key)])
def execute(request: ExecuteRequest, approval: None = Depends(require_write_approval_if_needed)) -> dict[str, Any]:
    try:
        result = manager.execute(request.capability, write=request.write, **request.payload)
        return {"ok": True, "result": result}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))


def require_write_approval_if_needed(
    request: ExecuteRequest,
    x_buph_approval: str | None = Header(default=None),
) -> None:
    if request.write:
        require_write_approval(x_buph_approval)
