from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


DEFAULT_CONFIG: Dict[str, Any] = {
    "profile": "default",
    "discovery": {
        "deep": False,
        "ignore_dirs": [".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__", ".pytest_cache"],
    },
    "scoring": {"penalties": {"HIGH": 15, "MEDIUM": 8, "LOW": 3}},
    "thresholds": {"large_file_mb": 25},
    "plugins": {"enabled": ["base", "python", "node"]},
}


def deep_merge(a: Dict[str, Any], b: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(a)
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_config(path: Optional[Path]) -> Dict[str, Any]:
    if not path:
        return dict(DEFAULT_CONFIG)
    if not path.exists():
        return dict(DEFAULT_CONFIG)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(data, dict):
            return dict(DEFAULT_CONFIG)
        return deep_merge(DEFAULT_CONFIG, data)
    except Exception:
        return dict(DEFAULT_CONFIG)
