from __future__ import annotations

import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Set, Optional

from .checks.base import Finding, Severity
from .config import load_config
from .detector import detect_project
from .discovery import discover_projects
from .plugins import build_checks


@dataclass(frozen=True)
class ProjectAudit:
    name: str
    root: Path
    project_info: dict
    findings: List[Finding]
    penalties: Dict[Severity, int]

    @property
    def score(self) -> int:
        score = 100
        for f in self.findings:
            score -= self.penalties[f.severity]
        return max(0, min(100, score))


@dataclass(frozen=True)
class AuditResult:
    zip_path: Path
    projects: List[ProjectAudit]
    profile: str
    penalties: Dict[Severity, int]

    @property
    def all_findings(self) -> List[Finding]:
        out: List[Finding] = []
        for p in self.projects:
            out.extend(p.findings)
        return out

    @property
    def score(self) -> int:
        if not self.projects:
            return 100
        return round(sum(p.score for p in self.projects) / len(self.projects))

    @property
    def has_high(self) -> bool:
        return any(f.severity == Severity.HIGH for f in self.all_findings)


def audit_zip(
    zip_path: Path,
    *,
    deep: bool = False,
    profile: str = "default",
    config_path: Optional[Path] = None,
) -> AuditResult:
    cfg = load_config(config_path)
    # CLI flags override config
    cfg["profile"] = profile or cfg.get("profile", "default")
    if deep:
        cfg.setdefault("discovery", {})["deep"] = True

    ignore_dirs = set(cfg.get("discovery", {}).get("ignore_dirs", []))

    pen_cfg = cfg.get("scoring", {}).get("penalties", {})
    penalties = {
        Severity.HIGH: int(pen_cfg.get("HIGH", 15)),
        Severity.MEDIUM: int(pen_cfg.get("MEDIUM", 8)),
        Severity.LOW: int(pen_cfg.get("LOW", 3)),
    }

    enabled = cfg.get("plugins", {}).get("enabled", ["base"])
    checks = build_checks(enabled)

    with tempfile.TemporaryDirectory(prefix="repo_audit_") as td:
        extracted = Path(td) / "unzipped"
        extracted.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(extracted)

        project_roots = discover_projects(extracted, deep=bool(cfg.get("discovery", {}).get("deep", False)), ignore_dirs=ignore_dirs)

        audits: List[ProjectAudit] = []
        for pr in project_roots:
            info = detect_project(pr, ignore_dirs=ignore_dirs)
            findings: List[Finding] = []
            for chk in checks:
                findings.extend(chk.run(pr, info, cfg))

            tagged: List[Finding] = []
            for f in findings:
                tagged.append(
                    Finding(
                        category=f.category,
                        severity=f.severity,
                        title=f.title,
                        message=f.message,
                        suggestion=f.suggestion,
                        fix_id=f.fix_id,
                        project=pr.name,
                    )
                )

            audits.append(ProjectAudit(name=pr.name, root=pr, project_info=info, findings=tagged, penalties=penalties))

        return AuditResult(zip_path=zip_path, projects=audits, profile=cfg["profile"], penalties=penalties)
