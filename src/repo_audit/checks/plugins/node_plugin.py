from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from ..base import Check, Finding, Severity


class NodeLockfileCheck(Check):
    name = "node_lockfile"
    category = "Node"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        if not project_info.get("is_node"):
            return []
        top = {p.name for p in root.glob("*") if p.is_file()}
        has_lock = any(n in top for n in ("package-lock.json", "yarn.lock", "pnpm-lock.yaml"))
        if has_lock:
            return []
        sev = Severity.LOW if cfg.get("profile") == "default" else Severity.MEDIUM
        return [
            Finding(
                category=self.category,
                severity=sev,
                title="No lockfile detected",
                message="Lockfiles make installs reproducible (npm/yarn/pnpm).",
                suggestion="Commit package-lock.json / yarn.lock / pnpm-lock.yaml.",
            )
        ]


class NodeScriptsCheck(Check):
    name = "node_scripts"
    category = "Node"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        if not project_info.get("is_node"):
            return []
        pkg = root / "package.json"
        if not pkg.exists():
            return []
        try:
            data = json.loads(pkg.read_text(encoding="utf-8"))
        except Exception:
            return [
                Finding(
                    category=self.category,
                    severity=Severity.MEDIUM,
                    title="package.json is not valid JSON",
                    message="Invalid JSON prevents tooling from working properly.",
                    suggestion="Fix JSON syntax in package.json.",
                )
            ]
        scripts = (data.get("scripts") or {}) if isinstance(data, dict) else {}
        if cfg.get("profile") != "strict":
            return []
        missing = [s for s in ("test", "lint") if s not in scripts]
        if not missing:
            return []
        return [
            Finding(
                category=self.category,
                severity=Severity.LOW,
                title="Missing common npm scripts (strict profile)",
                message=f"Missing: {', '.join(missing)}.",
                suggestion="Add scripts like `test` and `lint` for CI integration.",
            )
        ]


def node_checks() -> List[Check]:
    return [NodeLockfileCheck(), NodeScriptsCheck()]
