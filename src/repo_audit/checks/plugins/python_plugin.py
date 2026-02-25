from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Set

from ..base import Check, Finding, Severity


class PythonPackagingCheck(Check):
    name = "python_packaging"
    category = "Python"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        if not project_info.get("is_python"):
            return []
        top = {p.name for p in root.glob("*") if p.is_file()}
        has_pyproject = "pyproject.toml" in top
        has_requirements = "requirements.txt" in top
        if has_pyproject or has_requirements:
            return []
        sev = Severity.MEDIUM if cfg.get("profile") == "default" else Severity.HIGH
        return [
            Finding(
                category=self.category,
                severity=sev,
                title="No Python dependency manifest found",
                message="No pyproject.toml or requirements.txt detected at project root.",
                suggestion="Add pyproject.toml (recommended) or requirements.txt to make installs reproducible.",
            )
        ]


class PythonTestsCheck(Check):
    name = "python_tests"
    category = "Python"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        if not project_info.get("is_python"):
            return []
        has_tests = any(p.is_dir() and p.name.lower() in {"tests", "test"} for p in root.iterdir())
        if has_tests:
            return []
        sev = Severity.LOW if cfg.get("profile") == "default" else Severity.MEDIUM
        return [
            Finding(
                category=self.category,
                severity=sev,
                title="No tests/ directory detected",
                message="Tests improve confidence and enable CI to catch regressions.",
                suggestion="Add tests/ and a minimal test suite (pytest is common).",
            )
        ]


class PythonToolingCheck(Check):
    name = "python_tooling"
    category = "Python"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        if not project_info.get("is_python"):
            return []
        top = {p.name for p in root.glob("*") if p.is_file()}
        has_ruff = any(n.lower().startswith(".ruff") for n in top) or ("pyproject.toml" in top)
        # we keep it mild to avoid being opinionated; strict profile expects lint config mentioned in README/CI.
        if cfg.get("profile") != "strict":
            return []
        if has_ruff:
            return []
        return [
            Finding(
                category=self.category,
                severity=Severity.LOW,
                title="No lint tooling config detected",
                message="Strict profile expects consistent formatting/linting.",
                suggestion="Add ruff configuration (pyproject.toml is fine) and run it in CI.",
            )
        ]


def python_checks() -> List[Check]:
    return [PythonPackagingCheck(), PythonTestsCheck(), PythonToolingCheck()]
