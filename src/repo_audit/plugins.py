from __future__ import annotations

from typing import Dict, List

from .checks.base import Check
from .checks.plugins.base_plugin import base_checks
from .checks.plugins.python_plugin import python_checks
from .checks.plugins.node_plugin import node_checks


PLUGIN_REGISTRY = {
    "base": base_checks,
    "python": python_checks,
    "node": node_checks,
}


def build_checks(enabled: List[str]) -> List[Check]:
    checks: List[Check] = []
    for name in enabled:
        factory = PLUGIN_REGISTRY.get(name)
        if factory:
            checks.extend(factory())
    return checks
