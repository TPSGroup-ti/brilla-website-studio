import pytest
from buph.manager import AdapterManager, AdapterSpec


def test_failover_to_secondary_adapter():
    manager = AdapterManager()
    def unavailable(**kwargs):
        raise TimeoutError("provider timeout")
    manager.register(AdapterSpec("primary", "search", unavailable, priority=1))
    manager.register(AdapterSpec("backup", "search", lambda **kwargs: "backup", priority=2))
    assert manager.execute("search") == "backup"
    assert manager.status()["adapters"][0]["healthy"] is False


def test_write_only_uses_non_readonly_adapter():
    manager = AdapterManager()
    manager.register(AdapterSpec("reader", "save", lambda **kwargs: "read", read_only=True))
    manager.register(AdapterSpec("writer", "save", lambda **kwargs: "saved", read_only=False))
    assert manager.execute("save", write=True) == "saved"


def test_unknown_capability_fails_closed():
    manager = AdapterManager()
    with pytest.raises(LookupError):
        manager.execute("missing")


def test_attempts_are_bounded():
    manager = AdapterManager(max_attempts=1)
    manager.register(AdapterSpec("first", "x", lambda **kwargs: (_ for _ in ()).throw(TimeoutError()), priority=1))
    manager.register(AdapterSpec("second", "x", lambda **kwargs: "ok", priority=2))
    with pytest.raises(RuntimeError):
        manager.execute("x")


def test_auth_errors_are_not_retried():
    manager = AdapterManager()
    calls = []
    def denied(**kwargs):
        calls.append(1)
        raise PermissionError("denied")
    manager.register(AdapterSpec("primary", "x", denied, priority=1))
    manager.register(AdapterSpec("backup", "x", lambda **kwargs: "should not run", priority=2))
    with pytest.raises(PermissionError):
        manager.execute("x")
    assert len(calls) == 1
