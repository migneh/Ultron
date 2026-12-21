"""FastAPI server for the Ultron Web Holographic HUD and REST API."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ultron.core.engine import UltronEngine


class CommandRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)


class PersonaRequest(BaseModel):
    persona_id: str = Field(..., min_length=1)


class FlagRequest(BaseModel):
    flag: str
    enabled: bool


class SnapshotRequest(BaseModel):
    label: str = "hud-snapshot"


def create_app(root_dir: Path | None = None, data_dir: Path | None = None) -> FastAPI:
    resolved_root = (root_dir or Path(__file__).resolve().parent.parent.parent).resolve()
    engine = UltronEngine(root_dir=resolved_root, data_dir=data_dir)
    app = FastAPI(title="Ultron AI Assistant API", version=engine.versioning.current_version)
    app.state.engine = engine

    @app.get("/api/status")
    def get_status() -> dict:
        return engine.get_status()

    @app.post("/api/command")
    def post_command(req: CommandRequest) -> dict:
        return engine.handle_command(req.message, source="hud")

    @app.get("/api/personas")
    def get_personas() -> dict:
        return {
            "active": engine.personas.get_dict(),
            "personas": engine.personas.list_all(),
        }

    @app.post("/api/persona")
    def set_persona(req: PersonaRequest) -> dict:
        try:
            active = engine.switch_persona(req.persona_id)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"active": active}

    @app.post("/api/sentry/scan")
    def run_sentry_scan() -> dict:
        report = engine.sentry.scan()
        engine.gatekeeper.log_event(
            "sentry_scan",
            f"Scan complete: {report['posture']} ({report['findings_count']} findings)",
            "INFO",
            "LOW" if report["risk_score"] < 15 else "HIGH",
        )
        return report

    @app.get("/api/approvals")
    def get_approvals(status: str | None = None) -> dict:
        return {"items": engine.gatekeeper.list_queue(status=status)}

    @app.post("/api/approvals/{approval_id}/approve")
    def approve_item(approval_id: str) -> dict:
        try:
            return engine.gatekeeper.resolve(approval_id, approved=True)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/approvals/{approval_id}/deny")
    def deny_item(approval_id: str) -> dict:
        try:
            return engine.gatekeeper.resolve(approval_id, approved=False)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/audit")
    def get_audit(limit: int = 40) -> dict:
        return {"events": engine.gatekeeper.get_audit_log(limit=limit)}

    @app.get("/api/version")
    def get_version() -> dict:
        return engine.versioning.get_info()

    @app.post("/api/version/flags")
    def set_flag(req: FlagRequest) -> dict:
        try:
            out = engine.versioning.set_flag(req.flag, req.enabled)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        engine.gatekeeper.log_event("flag_toggle", f"Flag {req.flag} -> {req.enabled}", "ALLOW", "LOW")
        return out

    @app.get("/api/version/snapshots")
    def list_snapshots() -> dict:
        return {"snapshots": engine.versioning.list_snapshots()}

    @app.post("/api/version/snapshots")
    def create_snapshot(req: SnapshotRequest) -> dict:
        snap = engine.versioning.create_snapshot(req.label)
        engine.gatekeeper.log_event("snapshot_created", f"Created {snap['id']} ({snap['label']})", "ALLOW", "LOW")
        return snap

    @app.post("/api/version/rollback/{snap_id}")
    def rollback_snapshot(snap_id: str) -> dict:
        try:
            snap = engine.versioning.rollback(snap_id)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        engine.personas.switch(engine.versioning.get_active_persona())
        engine.gatekeeper.log_event("snapshot_rollback", f"Rolled back to {snap_id}", "ALLOW", "MEDIUM")
        return {"rolled_back_to": snap, "status": engine.get_status()}

    web_dir = resolved_root / "web"
    if web_dir.exists():
        app.mount("/static", StaticFiles(directory=str(web_dir)), name="static")

        @app.get("/")
        def serve_hud() -> FileResponse:
            return FileResponse(str(web_dir / "index.html"))

    return app


app = create_app()
