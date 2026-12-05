"""Provider-neutral, health-aware adapter registry with bounded failover."""
from dataclasses import dataclass, field
from time import time
from typing import Any, Callable


@dataclass
class AdapterSpec:
    name: str
    capability: str
    handler: Callable[..., Any]
    priority: int = 100
    read_only: bool = True
    enabled: bool = True
    healthy: bool = True
    failures: int = 0
    last_error: str | None = None
    last_checked_at: float | None = None

    def public(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "capability": self.capability,
            "priority": self.priority,
            "read_only": self.read_only,
            "enabled": self.enabled,
            "healthy": self.healthy,
            "failures": self.failures,
            "last_error": self.last_error,
            "last_checked_at": self.last_checked_at,
        }


@dataclass
class AdapterManager:
    max_attempts: int = 3
    _adapters: dict[str, AdapterSpec] = field(default_factory=dict)

    def register(self, adapter: AdapterSpec) -> None:
        if not adapter.name.strip() or not adapter.capability.strip():
            raise ValueError("Adapter name and capability are required")
        if adapter.name in self._adapters:
            raise ValueError(f"Adapter already registered: {adapter.name}")
        self._adapters[adapter.name] = adapter

    def discover(self, capability: str | None = None) -> list[dict[str, Any]]:
        items = [
            a for a in self._adapters.values()
            if a.enabled and (capability is None or a.capability == capability)
        ]
        return [a.public() for a in sorted(items, key=lambda x: (x.priority, x.name))]

    def execute(self, capability: str, *, write: bool = False, **payload: Any) -> Any:
        candidates = sorted(
            (a for a in self._adapters.values()
             if a.capability == capability and a.enabled and a.healthy
             and (not write or not a.read_only)),
            key=lambda x: (x.priority, x.name),
        )
        if not candidates:
            raise LookupError(f"No eligible healthy adapter for: {capability}")

        errors: list[str] = []
        for adapter in candidates[: self.max_attempts]:
            try:
                result = adapter.handler(**payload)
                adapter.healthy = True
                adapter.failures = 0
                adapter.last_error = None
                adapter.last_checked_at = time()
                return result
            except (PermissionError, ValueError) as exc:
                # Authorization and validation failures are not transient.
                adapter.last_error = type(exc).__name__
                adapter.last_checked_at = time()
                raise
            except Exception as exc:
                adapter.healthy = False
                adapter.failures += 1
                adapter.last_error = type(exc).__name__
                adapter.last_checked_at = time()
                errors.append(f"{adapter.name}:{type(exc).__name__}")
        raise RuntimeError("All eligible adapters failed: " + ", ".join(errors))

    def set_enabled(self, name: str, enabled: bool) -> None:
        if name not in self._adapters:
            raise LookupError(f"Unknown adapter: {name}")
        self._adapters[name].enabled = enabled

    def status(self) -> dict[str, Any]:
        return {
            "count": len(self._adapters),
            "adapters": [
                a.public() for a in sorted(
                    self._adapters.values(), key=lambda x: (x.priority, x.name)
                )
            ],
        }
