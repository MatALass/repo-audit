from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Set

from ..base import Check, Finding, Severity
from ...security import scan_for_secrets


def _has_case_insensitive(top_files: set[str], filename: str) -> bool:
    want = filename.lower()
    return any(f.lower() == want for f in top_files)


class DocsCheck(Check):
    name = "docs"
    category = "Docs"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        top_files = {p.name for p in root.glob("*") if p.is_file()}
        findings: List[Finding] = []
        if not _has_case_insensitive(top_files, "README.md"):
            findings.append(
                Finding(
                    category=self.category,
                    severity=Severity.HIGH if cfg.get("profile") == "strict" else Severity.HIGH,
                    title="Missing README.md",
                    message="A README is the first thing people see; without it the repo looks unfinished.",
                    suggestion="Add README.md with overview, install, usage, contributing, and license sections.",
                    fix_id="add_readme",
                )
            )
        if not _has_case_insensitive(top_files, "CONTRIBUTING.md"):
            findings.append(
                Finding(
                    category=self.category,
                    severity=Severity.LOW,
                    title="No CONTRIBUTING.md",
                    message="Contribution guidelines help collaborators (even future-you).",
                    suggestion="Add CONTRIBUTING.md with setup, style rules, and PR guidelines.",
                    fix_id="add_contributing",
                )
            )
        return findings


class LegalCheck(Check):
    name = "legal"
    category = "Legal"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        top_files = {p.name for p in root.glob("*") if p.is_file()}
        has_license = any(f.lower().startswith("license") for f in top_files)
        if has_license:
            return []
        return [
            Finding(
                category=self.category,
                severity=Severity.MEDIUM if cfg.get("profile") == "default" else Severity.HIGH,
                title="Missing LICENSE",
                message="Without a license, default is effectively 'all rights reserved' for others.",
                suggestion="Add an explicit license (MIT/Apache-2.0/GPL depending on your needs).",
                fix_id="add_license_mit",
            )
        ]


class DevXCheck(Check):
    name = "devx"
    category = "DevX"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        findings: List[Finding] = []
        top_files = {p.name for p in root.glob("*") if p.is_file()}
        ci = root / ".github" / "workflows" / "ci.yml"

        if ".gitignore" not in top_files:
            findings.append(
                Finding(
                    category=self.category,
                    severity=Severity.MEDIUM,
                    title="Missing .gitignore",
                    message="Generated files and env folders may get committed by accident.",
                    suggestion="Add a .gitignore adapted to your stack (or a generic one).",
                    fix_id="add_gitignore",
                )
            )

        if not ci.exists() and (project_info.get("is_python") or project_info.get("is_node")):
            findings.append(
                Finding(
                    category=self.category,
                    severity=Severity.LOW if cfg.get("profile") == "default" else Severity.MEDIUM,
                    title="No CI workflow detected",
                    message="Running tests automatically on push/PR improves reliability.",
                    suggestion="Add GitHub Actions workflow for your stack.",
                    fix_id="add_ci",
                )
            )

        if ".editorconfig" not in top_files:
            findings.append(
                Finding(
                    category=self.category,
                    severity=Severity.LOW,
                    title="No .editorconfig",
                    message="EditorConfig helps keep formatting consistent across editors.",
                    suggestion="Add .editorconfig (recommended).",
                )
            )

        return findings


class SecurityCheck(Check):
    name = "security"
    category = "Security"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        ignore = set(cfg.get("discovery", {}).get("ignore_dirs", []))
        hits = scan_for_secrets(root, ignore_dirs=ignore)
        if not hits:
            return []
        sample = hits[:5]
        details = "; ".join([f"{h.kind} in {h.path}" for h in sample])
        return [
            Finding(
                category=self.category,
                severity=Severity.HIGH,
                title="Potential secrets or sensitive files detected",
                message=f"Found {len(hits)} suspicious item(s). Sample: {details}",
                suggestion="Remove secrets from the repo. Use env vars and add sensitive files to .gitignore.",
            )
        ]


class LargeFilesCheck(Check):
    name = "large_files"
    category = "Repo Hygiene"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        ignore = set(cfg.get("discovery", {}).get("ignore_dirs", []))
        threshold_mb = int(cfg.get("thresholds", {}).get("large_file_mb", 25))
        threshold = threshold_mb * 1024 * 1024

        big = []
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            if any(part in ignore for part in p.parts):
                continue
            try:
                size = p.stat().st_size
            except OSError:
                continue
            if size >= threshold:
                big.append((p.relative_to(root).as_posix(), size))
            if len(big) >= 5:
                break

        if not big:
            return []

        sample = ", ".join([f"{name} ({sz//(1024*1024)}MB)" for name, sz in big[:3]])
        return [
            Finding(
                category=self.category,
                severity=Severity.MEDIUM,
                title="Large files detected",
                message=f"Large files can bloat git history. Sample: {sample}",
                suggestion="Consider Git LFS for large assets, or move generated artifacts to releases.",
            )
        ]


def base_checks() -> List[Check]:
    return [DocsCheck(), LegalCheck(), DevXCheck(), SecurityCheck(), LargeFilesCheck()]
