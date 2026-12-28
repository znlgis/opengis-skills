from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_script(name):
    """Import scripts/<name>.py by path without adding scripts/ to sys.path."""
    path = ROOT / "scripts" / (name + ".py")
    spec = importlib.util.spec_from_file_location("tested_" + name.replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module