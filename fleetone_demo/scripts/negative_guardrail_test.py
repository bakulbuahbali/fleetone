#!/usr/bin/env python3
"""Compatibility entrypoint for the authoritative FleetOne Demo negative suite."""
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
runpy.run_path(str(ROOT / "scripts" / "negative_guardrail.py"), run_name="__main__")







