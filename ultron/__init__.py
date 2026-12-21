"""Ultron autonomous desktop intelligence core package."""

from pathlib import Path

__version__ = (Path(__file__).resolve().parent.parent / "VERSION").read_text(encoding="utf-8").strip()

__all__ = ["__version__"]
