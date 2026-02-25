from __future__ import annotations

import tempfile
import zipfile
from pathlib import Path

from .audit import AuditResult
from .templates import (
    codeowners_template,
    contributing_template,
    editorconfig_template,
    github_actions_node_ci,
    github_actions_python_ci,
    gitignore_generic,
    gitignore_node,
    gitignore_python,
    mit_license_template,
    readme_template,
    security_md_template,
)


def _has_case_insensitive(top_files: set[str], filename: str) -> bool:
    want = filename.lower()
    return any(f.lower() == want for f in top_files)


def apply_fix_safe(in_zip: Path, out_zip: Path, result: AuditResult, extras: bool = False) -> None:
    """Create a new zip with safe missing standard files added (never edits existing source code)."""
    with tempfile.TemporaryDirectory(prefix="repo_audit_fix_") as td:
        extracted = Path(td) / "unzipped"
        extracted.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(in_zip, "r") as z:
            z.extractall(extracted)

        children = [p for p in extracted.iterdir() if p.name not in (".DS_Store", "__MACOSX")]
        root = children[0] if len(children) == 1 and children[0].is_dir() else extracted

        if len(result.projects) >= 1:
            name_to_path = {p.name: root / p.name for p in result.projects if (root / p.name).exists()}
            project_roots = list(name_to_path.values()) if name_to_path else [root]
        else:
            project_roots = [root]

        for pr in project_roots:
            top_files = {p.name for p in pr.glob("*") if p.is_file()}

            is_python = (pr / "pyproject.toml").exists() or any(pr.rglob("*.py"))
            is_node = (pr / "package.json").exists()

            stack = []
            if is_python:
                stack.append("Python")
            if is_node:
                stack.append("Node")
            stack_str = ", ".join(stack) if stack else "Unknown"

            if not _has_case_insensitive(top_files, "README.md"):
                pr.joinpath("README.md").write_text(
                    readme_template(pr.name, stack=stack_str, with_badges=True),
                    encoding="utf-8",
                )

            if not _has_case_insensitive(top_files, "CONTRIBUTING.md"):
                pr.joinpath("CONTRIBUTING.md").write_text(contributing_template(), encoding="utf-8")

            if not any(f.lower().startswith("license") for f in top_files):
                pr.joinpath("LICENSE").write_text(mit_license_template(owner="Copyright (c)"), encoding="utf-8")

            if ".gitignore" not in top_files:
                if is_node and not is_python:
                    content = gitignore_node()
                elif is_python:
                    content = gitignore_python()
                else:
                    content = gitignore_generic()
                pr.joinpath(".gitignore").write_text(content, encoding="utf-8")

            workflows = pr / ".github" / "workflows"
            ci = workflows / "ci.yml"
            if not ci.exists() and (is_python or is_node):
                workflows.mkdir(parents=True, exist_ok=True)
                if is_node and not is_python:
                    ci.write_text(github_actions_node_ci(), encoding="utf-8")
                else:
                    ci.write_text(github_actions_python_ci(), encoding="utf-8")

            if extras:
                if ".editorconfig" not in top_files:
                    pr.joinpath(".editorconfig").write_text(editorconfig_template(), encoding="utf-8")
                if "SECURITY.md" not in top_files:
                    pr.joinpath("SECURITY.md").write_text(security_md_template(), encoding="utf-8")
                if "CODEOWNERS" not in top_files:
                    pr.joinpath("CODEOWNERS").write_text(codeowners_template(), encoding="utf-8")

        out_zip.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for p in extracted.rglob("*"):
                if p.is_dir():
                    continue
                z.write(p, p.relative_to(extracted).as_posix())
