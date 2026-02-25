from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Any, Dict, List

from .audit import AuditResult
from .checks.base import Finding, Severity


def _sev_icon(sev: Severity) -> str:
    return {Severity.HIGH: "🟥", Severity.MEDIUM: "🟧", Severity.LOW: "🟨"}[sev]


def _stack(project_info: dict) -> str:
    st = project_info.get("stack") or ["Unknown"]
    return ", ".join(st) if isinstance(st, list) else str(st)


def _category_scores(findings: List[Finding], penalties: Dict[Severity, int]) -> Dict[str, int]:
    by_cat = defaultdict(int)
    for f in findings:
        by_cat[f.category] += penalties[f.severity]
    out = {}
    for cat, pen in by_cat.items():
        out[cat] = max(0, 100 - pen)
    return dict(out)


def render_report_md(result: AuditResult) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    penalties = result.penalties
    lines: List[str] = []

    lines.append("# Repo Audit Report")
    lines.append("")
    lines.append(f"- ZIP: `{result.zip_path.name}`")
    lines.append(f"- Projects detected: **{len(result.projects)}**")
    lines.append(f"- Overall score: **{result.score}/100**")
    lines.append(f"- Generated: `{now}`")
    lines.append(f"- Profile: `{result.profile}`")
    lines.append("")
    lines.append("## Quality gates")
    lines.append("")
    lines.append(f"- HIGH findings present: **{'YES' if result.has_high else 'NO'}**")
    lines.append("")
    lines.append("## Quick wins")
    lines.append("")
    all_findings = result.all_findings
    quick = sorted(all_findings, key=lambda x: (x.severity.value, x.project or '', x.title))[:7]
    if not quick:
        lines.append("- ✅ Nothing critical found.")
    else:
        for f in quick:
            proj = f" ({f.project})" if f.project else ""
            lines.append(f"- {_sev_icon(f.severity)} **{f.title}**{proj} — {f.message}")
    lines.append("")
    lines.append("## Projects")
    lines.append("")
    for p in result.projects:
        lines.append(f"### {p.name}")
        lines.append("")
        lines.append(f"- Stack: **{_stack(p.project_info)}**")
        lines.append(f"- Score: **{p.score}/100**")
        cat_scores = _category_scores(p.findings, penalties)
        if cat_scores:
            lines.append("- Category scores:")
            for cat in sorted(cat_scores.keys()):
                lines.append(f"  - {cat}: **{cat_scores[cat]}/100**")
        lines.append("")
        grouped = defaultdict(list)
        for f in p.findings:
            grouped[f.category].append(f)
        for cat in sorted(grouped.keys()):
            lines.append(f"#### {cat}")
            lines.append("")
            for f in sorted(grouped[cat], key=lambda x: (x.severity.value, x.title)):
                lines.append(f"- {_sev_icon(f.severity)} **{f.title}**")
                lines.append(f"  - {f.message}")
                if f.suggestion:
                    lines.append(f"  - Suggestion: {f.suggestion}")
                if f.fix_id:
                    lines.append(f"  - Safe-fix id: `{f.fix_id}`")
            lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append("- `--fix-safe` only adds missing standard files; it does not modify your source code.")
    lines.append("- Secret scan is heuristic: always review findings manually.")
    return "\n".join(lines)


def render_report_json(result: AuditResult) -> Dict[str, Any]:
    return {
        "zip": result.zip_path.name,
        "profile": result.profile,
        "projects_detected": len(result.projects),
        "overall_score": result.score,
        "has_high": result.has_high,
        "projects": [
            {
                "name": p.name,
                "stack": _stack(p.project_info),
                "score": p.score,
                "findings": [
                    {
                        "category": f.category,
                        "severity": f.severity.name,
                        "title": f.title,
                        "message": f.message,
                        "suggestion": f.suggestion,
                        "fix_id": f.fix_id,
                    }
                    for f in p.findings
                ],
            }
            for p in result.projects
        ],
    }
