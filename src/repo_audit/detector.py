from __future__ import annotations

from pathlib import Path

PROJECT_MARKERS = {
    "README.md", "LICENSE", "CONTRIBUTING.md", ".gitignore",
    "Makefile", "Dockerfile", "docker-compose.yml",
    "pyproject.toml", "requirements.txt", "setup.py", "Pipfile",
    "package.json", "pnpm-lock.yaml", "yarn.lock", "package-lock.json",
    "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
    "go.mod", "Cargo.toml", "composer.json", "Gemfile", "Package.swift",
    "main.tf", "index.html", ".sln",
}

STACK_MARKERS = [
    ("Python", {"pyproject.toml", "requirements.txt", "setup.py", "Pipfile"}),
    ("Node", {"package.json", "pnpm-lock.yaml", "yarn.lock", "package-lock.json"}),
    ("Java/Maven", {"pom.xml"}),
    ("Java/Gradle", {"build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts"}),
    ("Go", {"go.mod"}),
    ("Rust", {"Cargo.toml"}),
    ("PHP", {"composer.json"}),
    ("Ruby", {"Gemfile"}),
    ("Swift", {"Package.swift"}),
    ("Terraform", {"main.tf"}),
    ("Dotnet", {".sln"}),
    ("Static Web", {"index.html"}),
]

CODE_EXTS = {
    ".py", ".js", ".ts", ".java", ".kt", ".cs", ".go", ".rs",
    ".php", ".rb", ".swift", ".c", ".cpp", ".h", ".html", ".css",
    ".scss", ".json", ".yml", ".yaml", ".toml",
}


def _has_any_suffix(root: Path, suffixes: set[str], ignore_dirs: set[str]) -> bool:
    for p in root.rglob("*"):
        if p.is_dir():
            continue
        if any(part in ignore_dirs for part in p.parts):
            continue
        if p.suffix.lower() in suffixes:
            return True
    return False


def detect_project(root: Path, ignore_dirs: set[str] | None = None) -> dict:
    ignore_dirs = ignore_dirs or set()
    top_files = {p.name for p in root.glob("*") if p.is_file()}
    all_files = []
    for p in root.rglob("*"):
        if p.is_file() and not any(part in ignore_dirs for part in p.parts):
            all_files.append(p.name)
    all_files_set = set(all_files)

    looks_like_project = bool(PROJECT_MARKERS & top_files)
    if not looks_like_project:
        looks_like_project = _has_any_suffix(root, CODE_EXTS, ignore_dirs) and len(all_files_set) > 0

    stack = []
    for label, markers in STACK_MARKERS:
        if markers & top_files:
            stack.append(label)

    if not stack:
        if _has_any_suffix(root, {".py"}, ignore_dirs):
            stack.append("Python")
        elif _has_any_suffix(root, {".js", ".ts"}, ignore_dirs):
            stack.append("JavaScript/TypeScript")
        elif _has_any_suffix(root, {".html", ".css"}, ignore_dirs):
            stack.append("Static Web")
        else:
            stack.append("Unknown")

    is_python = ("Python" in stack) or ("pyproject.toml" in top_files) or _has_any_suffix(root, {".py"}, ignore_dirs)
    is_node = ("Node" in stack) or ("package.json" in top_files)

    return {
        "looks_like_project": looks_like_project,
        "stack": stack,
        "is_python": is_python,
        "is_node": is_node,
        "top_files": sorted(top_files),
    }
