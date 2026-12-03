"""Launch Ultron and provide lightweight configuration/maintenance commands."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def _status() -> dict:
    """Return a local configuration summary without exposing credential values."""
    from ultron import __version__
    from ultron.core.wake_word import is_ready, settings as wake_settings
    from ultron.memory import config_manager

    config = config_manager.load_api_keys()
    try:
        wake = wake_settings(config)
        wake_info = {
            "valid": True,
            "enabled": config_manager.get_wake_word_enabled(),
            "model": wake.model if wake.model in ("hey_jarvis", "alexa", "hey_mycroft", "timer", "weather") else "custom",
            "label": wake.label,
            "threshold": wake.threshold,
            "ready": is_ready(wake),
        }
    except (ValueError, OSError):
        wake_info = {"valid": False, "enabled": config_manager.get_wake_word_enabled(), "ready": False}

    provider = config.get("ai_provider")
    model = config.get("ai_model")
    return {
        "application": "ultron-ai",
        "version": __version__,
        "configured": config_manager.is_configured(),
        "provider": provider if isinstance(provider, str) and provider else None,
        "model": model if isinstance(model, str) and model else None,
        "wake_word": wake_info,
    }


def _print_status(report: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, indent=2))
        return
    print(f"Ultron {report['version']}")
    print(f"Configuration: {'ready' if report['configured'] else 'incomplete'}")
    print(f"Provider: {report['provider'] or 'not selected'}")
    print(f"Model: {report['model'] or 'not selected'}")
    wake = report["wake_word"]
    if wake["valid"]:
        print(f"Wake word: {wake['label']} ({'on' if wake['enabled'] else 'off'}; "
              f"{'ready' if wake['ready'] else 'not ready'})")
    else:
        print("Wake word: invalid configuration")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Ultron desktop assistant")
    from ultron import __version__
    parser.add_argument("--version", action="version", version=f"Ultron {__version__}")
    commands = parser.add_subparsers(dest="command")

    start = commands.add_parser("start", help="launch the assistant")
    start.set_defaults(command="start")

    settings = commands.add_parser("settings", help="open assistant settings in the GUI")
    settings.set_defaults(command="settings")

    status = commands.add_parser("status", help="show local configuration status without secrets")
    status.add_argument("--json", action="store_true", help="machine-readable status output")

    version = commands.add_parser("version", help="show the application version")
    version.add_argument("--json", action="store_true", help="machine-readable version output")

    doctor = commands.add_parser("doctor", help="inspect prerequisite metadata without starting services")
    doctor.add_argument("--profile", choices=("desktop", "test", "workspace"), default="desktop")
    doctor.add_argument("--json", action="store_true", help="structured diagnostics without secret values")

    update = commands.add_parser("update", help="check, preview, or apply an update")
    update.add_argument("action", nargs="?", choices=("check", "preview", "apply"), default=None)
    update.add_argument("--check-only", action="store_true", help="legacy alias for 'update check'")
    update.add_argument("--dry-run", action="store_true", help="legacy alias for 'update preview'")
    update.add_argument("--force", action="store_true", help="apply even if already at the latest version")
    update.add_argument("--json", action="store_true", help="machine-readable output")

    args = parser.parse_args(argv)
    if args.command in (None, "start"):
        from ultron.app import main as run
        return run(open_settings=False)
    if args.command == "settings":
        from ultron.app import main as run
        return run(open_settings=True)
    if args.command == "status":
        _print_status(_status(), args.json)
        return 0
    if args.command == "version":
        print(json.dumps({"application": "ultron-ai", "version": __version__})
              if args.json else f"Ultron {__version__}")
        return 0
    if args.command == "doctor":
        from ultron.core.diagnostics import inspect
        report = inspect(args.profile)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"Ultron {__version__}: {args.profile} prerequisites "
                  + ("present" if report["prerequisites_present"] else "incomplete"))
            for dependency in report["dependencies"]:
                print(f"  {dependency['distribution']}: {dependency['status']}")
            print("Configuration: " + report["configuration_status"])
            print(report["limits"])
        return 0 if report["prerequisites_present"] else 1
    if args.command == "update":
        if args.check_only and args.dry_run:
            parser.error("--check-only and --dry-run cannot be combined")
        if args.action is not None and (args.check_only or args.dry_run):
            parser.error("use either an update action or a legacy update flag")
        action = args.action or ("preview" if args.dry_run else "check")
        if args.force and action != "apply":
            parser.error("--force is only valid with 'update apply'")

        import sys
        # Add the repo root (not scripts/) so `scripts.update` imports from any cwd.
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from scripts.update import main as update_main
        update_args = []
        if action == "check":
            update_args.append("--check-only")
        elif action == "preview":
            update_args.append("--dry-run")
        if args.force:
            update_args.append("--force")
        if args.json:
            update_args.append("--json")
        return update_main(update_args)

    parser.error("unknown command")


if __name__ == "__main__":
    raise SystemExit(main())
