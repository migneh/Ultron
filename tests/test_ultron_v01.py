from pathlib import Path

from fastapi.testclient import TestClient

from ultron.api.app import create_app
from ultron.core.engine import UltronEngine
from ultron.security.redactor import SecretRedactor


def test_secret_redactor_masks_otp_and_keys():
    redactor = SecretRedactor()
    res = redactor.redact("my otp is 482910 and key sk-1234567890abcdefghijklmnop")  # ultron-sentry: ignore
    assert "482910" not in res.sanitized_text
    assert "sk-1234567890" not in res.sanitized_text
    assert res.redacted_count >= 2
    assert "OTP_CODE" in res.categories
    assert "OPENAI_KEY" in res.categories


def test_engine_gatekeeper_block_and_approve(tmp_path: Path):
    engine = UltronEngine(root_dir=tmp_path, data_dir=tmp_path / ".ultron")

    blocked = engine.handle_command("rm -rf /", source="test")
    assert blocked["decision"]["decision"] == "BLOCK"

    queued = engine.handle_command("rm -rf temp_cache", source="test")
    assert queued["decision"]["decision"] == "APPROVE"
    approval_id = queued["decision"]["approval_id"]
    assert approval_id is not None

    resolved = engine.gatekeeper.resolve(approval_id, approved=True)
    assert resolved["status"] == "approved"


def test_version_snapshot_and_rollback(tmp_path: Path):
    (tmp_path / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    engine = UltronEngine(root_dir=tmp_path, data_dir=tmp_path / ".ultron")

    engine.switch_persona("jarvis")
    engine.versioning.set_flag("hybrid_cloud_router", True)
    snap = engine.versioning.create_snapshot("before-change")

    engine.switch_persona("tactical")
    engine.versioning.set_flag("hybrid_cloud_router", False)
    assert engine.versioning.get_active_persona() == "tactical"

    engine.versioning.rollback(snap["id"])
    assert engine.versioning.get_active_persona() == "jarvis"
    assert engine.versioning.is_enabled("hybrid_cloud_router") is True


def test_cyber_sentry_detects_env_and_secret(tmp_path: Path):
    (tmp_path / "clean.py").write_text("print('ok')\n", encoding="utf-8")
    (tmp_path / ".env").write_text("API_KEY=ghp_1234567890abcdefghij12345\n", encoding="utf-8")  # ultron-sentry: ignore
    engine = UltronEngine(root_dir=tmp_path, data_dir=tmp_path / ".ultron")
    report = engine.sentry.scan()
    assert report["findings_count"] >= 2
    assert report["posture"] in {"GUARDED", "ELEVATED"}


def test_api_endpoints(tmp_path: Path):
    (tmp_path / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    app = create_app(root_dir=tmp_path, data_dir=tmp_path / ".ultron")
    client = TestClient(app)

    status = client.get("/api/status")
    assert status.status_code == 200
    assert status.json()["version"] == "0.1.0"

    p = client.post("/api/persona", json={"persona_id": "friday"})
    assert p.status_code == 200
    assert p.json()["active"]["id"] == "friday"

    cmd = client.post("/api/command", json={"message": "status report"})
    assert cmd.status_code == 200
    assert "FRIDAY" in cmd.json()["reply"]

    snap = client.post("/api/version/snapshots", json={"label": "test-snap"})
    assert snap.status_code == 200
    snap_id = snap.json()["id"]

    rb = client.post(f"/api/version/rollback/{snap_id}")
    assert rb.status_code == 200
