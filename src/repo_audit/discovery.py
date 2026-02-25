from __future__ import annotations

from pathlib import Path
from typing import List, Set

from .detector import PROJECT_MARKERS, detect_project

DEFAULT_IGNORE = {".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__", ".pytest_cache"}


def _project_root_from_extracted(extracted: Path) -> Path:
    children = [p for p in extracted.iterdir() if p.name not in (".DS_Store", "__MACOSX")]
    if len(children) == 1 and children[0].is_dir():
        return children[0]
    return extracted


def discover_projects(root_extracted: Path, deep: bool, ignore_dirs: Set[str]) -> List[Path]:
    root = _project_root_from_extracted(root_extracted)
    ignore_dirs = set(ignore_dirs) | DEFAULT_IGNORE

    if not deep:
        info = detect_project(root, ignore_dirs=ignore_dirs)
        if info.get("looks_like_project"):
            return [root]

        # 1-level scan fallback
        projects = []
        for child in root.iterdir():
            if not child.is_dir() or child.name in ignore_dirs:
                continue
            ci = detect_project(child, ignore_dirs=ignore_dirs)
            if ci.get("looks_like_project"):
                projects.append(child)
        return projects or [root]

    # Deep scan: locate marker files and treat their parent dirs as project roots
    candidates: Set[Path] = set()
    for p in root.rglob("*"):
        if p.is_dir():
            continue
        if any(part in ignore_dirs for part in p.parts):
            continue
        if p.name in PROJECT_MARKERS:
            candidates.add(p.parent)

    # If nothing found, fall back to root
    if not candidates:
        return [root]

    # Normalize: prefer higher-level dirs when nested, but keep distinct roots when they differ by >=2 levels
    cand_sorted = sorted(candidates, key=lambda x: len(x.parts))
    final: List[Path] = []
    for c in cand_sorted:
        if any(str(c).startswith(str(existing) + str(Path("/")).replace("//","/")) for existing in final):
            # nested under an existing root -> keep only if it contains a primary build marker not in parent
            # (simple rule: keep if it has its own package.json/pyproject/pom/go.mod/Cargo.toml)
            own = {p.name for p in c.glob("*") if p.is_file()}
            primary = {"pyproject.toml", "package.json", "pom.xml", "go.mod", "Cargo.toml", "composer.json", "Gemfile"}
            if own & primary:
                final.append(c)
        else:
            final.append(c)

    # Ensure they look like projects (heuristic)
    out = []
    for pr in final:
        if detect_project(pr, ignore_dirs=ignore_dirs).get("looks_like_project"):
            out.append(pr)
    return out or [root]
