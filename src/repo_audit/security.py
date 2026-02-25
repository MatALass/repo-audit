from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Set


@dataclass(frozen=True)
class SecretHit:
    path: str
    kind: str
    snippet: str


_PATTERNS = [
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key Block", re.compile(r"-----BEGIN (RSA|EC|OPENSSH|DSA) PRIVATE KEY-----")),
    ("Generic API Key", re.compile(r"(?i)\b(api_key|apikey|secret_key|token)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
]
_SENSITIVE_FILES = {".env", ".env.local", ".pypirc", "id_rsa", "id_ed25519"}


def scan_for_secrets(root: Path, ignore_dirs: Set[str], max_bytes_per_file: int = 300_000) -> List[SecretHit]:
    hits: List[SecretHit] = []
    for p in root.rglob("*"):
        if p.is_dir():
            continue
        if any(part in ignore_dirs for part in p.parts):
            continue
        rel = p.relative_to(root).as_posix()
        if p.name in _SENSITIVE_FILES:
            hits.append(SecretHit(path=rel, kind="Sensitive file", snippet=f"File `{p.name}` found"))

        try:
            if p.stat().st_size > max_bytes_per_file:
                continue
        except OSError:
            continue

        try:
            content = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        for kind, rgx in _PATTERNS:
            m = rgx.search(content)
            if not m:
                continue
            snippet = content[m.start() : min(len(content), m.end() + 40)].strip().replace("\n", "\\n")
            hits.append(SecretHit(path=rel, kind=kind, snippet=snippet[:180]))
    return hits
