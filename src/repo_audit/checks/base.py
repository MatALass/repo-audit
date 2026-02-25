from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import List, Dict, Any


class Severity(Enum):
    HIGH = 0
    MEDIUM = 1
    LOW = 2


@dataclass(frozen=True)
class Finding:
    category: str
    severity: Severity
    title: str
    message: str
    suggestion: str | None = None
    fix_id: str | None = None
    project: str | None = None


class Check:
    name: str = "check"
    category: str = "General"

    def run(self, root: Path, project_info: dict, cfg: Dict[str, Any]) -> List[Finding]:
        raise NotImplementedError
