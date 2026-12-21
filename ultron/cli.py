"""Terminal CLI for Ultron (shares UltronEngine with the Web Holographic HUD)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from ultron.core.engine import UltronEngine


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2))


def _repl(engine: UltronEngine) -> int:
    p = engine.personas.active
    print(f"ULTRON v{engine.versioning.current_version} Terminal CLI | Persona: {p.name}")
    print("Type a command, or 'exit' to quit. Special: /status, /scan, /persona <name>")
    while True:
        try:
            raw = input(f"\n[{engine.personas.active.name}] > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Ultron CLI.")
            return 0
        if not raw:
            continue
        if raw.lower() in {"exit", "quit", "/exit", "/quit"}:
            print("Ultron CLI standing down.")
            return 0
        if raw == "/status":
            s = engine.get_status()
            print(
                f"v{s['version']} | persona={s['persona']['id']} | "
                f"posture={s['sentry']['posture']} ({s['sentry']['risk_score']}/100) | "
                f"pending_approvals={s['pending_approvals']}"
            )
            continue
        if raw == "/scan":
            r = engine.sentry.scan()
            print(f"Sentry: {r['posture']} | risk={r['risk_score']}/100 | files={r['scanned_files']} | findings={r['findings_count']}")
            continue
        if raw.startswith("/persona "):
            target = raw.split(" ", 1)[1].strip()
            try:
                out = engine.switch_persona(target)
                print(f"Switched persona to {out['name']}: {out['greeting']}")
            except ValueError as exc:
                print(f"Error: {exc}")
            continue

        result = engine.handle_command(raw, source="cli")
        print(result["reply"])
        if result["redacted_count"]:
            print(f"  [redactor] scrubbed {result['redacted_count']} secret(s)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ultron", description="Ultron AI Assistant CLI")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("status", help="Show Ultron status, persona, and sentry posture")
    sub.add_parser("repl", help="Launch interactive terminal chat")

    chat_p = sub.add_parser("chat", help="Send a single command/message to Ultron")
    chat_p.add_argument("message", nargs="+", help="Message or directive")

    persona_p = sub.add_parser("persona", help="List or switch active persona")
    persona_sub = persona_p.add_subparsers(dest="persona_cmd")
    persona_sub.add_parser("list", help="List available personas")
    set_p = persona_sub.add_parser("set", help="Switch persona")
    set_p.add_argument("name", help="ultron | jarvis | friday | tactical")

    sentry_p = sub.add_parser("sentry", help="Cyber Security Sentry commands")
    sentry_sub = sentry_p.add_subparsers(dest="sentry_cmd")
    sentry_sub.add_parser("scan", help="Scan workspace for exposed secrets and risks")

    app_p = sub.add_parser("approve", help="Manage approval queue")
    app_sub = app_p.add_subparsers(dest="app_cmd")
    app_sub.add_parser("list", help="List queued approvals")
    yes_p = app_sub.add_parser("yes", help="Approve a queued action")
    yes_p.add_argument("id")
    no_p = app_sub.add_parser("no", help="Deny a queued action")
    no_p.add_argument("id")

    aud_p = sub.add_parser("audit", help="View recent audit log entries")
    aud_p.add_argument("--limit", type=int, default=20)

    ver_p = sub.add_parser("version", help="Version system, feature flags, snapshots, rollback")
    ver_sub = ver_p.add_subparsers(dest="ver_cmd")
    ver_sub.add_parser("info", help="Show version info and roadmap")
    ver_sub.add_parser("flags", help="List feature flags")
    tog_p = ver_sub.add_parser("toggle", help="Set a feature flag on or off")
    tog_p.add_argument("flag")
    tog_p.add_argument("value", choices=["on", "off"])
    snap_p = ver_sub.add_parser("snapshot", help="Create a config snapshot")
    snap_p.add_argument("label", nargs="?", default="cli-snapshot")
    ver_sub.add_parser("snapshots", help="List saved snapshots")
    rb_p = ver_sub.add_parser("rollback", help="Rollback to a snapshot ID")
    rb_p.add_argument("id")

    serve_p = sub.add_parser("serve", help="Start the Web Holographic HUD & API server")
    serve_p.add_argument("--host", default="0.0.0.0")
    serve_p.add_argument("--port", type=int, default=8000)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    engine = UltronEngine(root_dir=Path.cwd())

    if args.command in (None, "repl"):
        return _repl(engine)
    if args.command == "status":
        _print_json(engine.get_status())
        return 0
    if args.command == "chat":
        out = engine.handle_command(" ".join(args.message), source="cli")
        _print_json(out)
        return 0
    if args.command == "persona":
        if args.persona_cmd == "set":
            _print_json(engine.switch_persona(args.name))
        else:
            _print_json(engine.personas.list_all())
        return 0
    if args.command == "sentry":
        _print_json(engine.sentry.scan())
        return 0
    if args.command == "approve":
        if args.app_cmd == "yes":
            _print_json(engine.gatekeeper.resolve(args.id, approved=True))
        elif args.app_cmd == "no":
            _print_json(engine.gatekeeper.resolve(args.id, approved=False))
        else:
            _print_json(engine.gatekeeper.list_queue())
        return 0
    if args.command == "audit":
        _print_json(engine.gatekeeper.get_audit_log(limit=args.limit))
        return 0
    if args.command == "version":
        if args.ver_cmd == "flags":
            _print_json(engine.versioning.get_info()["feature_flags"])
        elif args.ver_cmd == "toggle":
            _print_json(engine.versioning.set_flag(args.flag, args.value == "on"))
        elif args.ver_cmd == "snapshot":
            _print_json(engine.versioning.create_snapshot(args.label))
        elif args.ver_cmd == "snapshots":
            _print_json(engine.versioning.list_snapshots())
        elif args.ver_cmd == "rollback":
            _print_json(engine.versioning.rollback(args.id))
        else:
            _print_json(engine.versioning.get_info())
        return 0
    if args.command == "serve":
        import uvicorn
        uvicorn.run("ultron.api.app:app", host=args.host, port=args.port, reload=False)
        return 0

    parser.print_help(sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
