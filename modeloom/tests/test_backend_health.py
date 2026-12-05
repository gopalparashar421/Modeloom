from modeloom.application.backend_health import BackendHealth, BackendStatus


def test_defaults_to_starting_before_probe() -> None:
    h = BackendHealth()
    assert h.status == BackendStatus.STARTING
    assert "Checking" in h.detail


def test_ready_when_both_up() -> None:
    h = BackendHealth()
    h.refresh_from_flags(postgres_ok=True, redis_ok=True)
    assert h.status == BackendStatus.READY


def test_unhealthy_lists_missing() -> None:
    h = BackendHealth()
    h.refresh_from_flags(postgres_ok=False, redis_ok=True)
    assert h.status == BackendStatus.UNHEALTHY
    assert "Postgres" in h.detail
    assert "docker compose" in h.detail
