from __future__ import annotations

import html
from datetime import datetime
from typing import List

from .audit import AuditResult
from .checks.base import Finding, Severity


def _sev_badge(sev: Severity) -> str:
    cls = {Severity.HIGH: "high", Severity.MEDIUM: "med", Severity.LOW: "low"}[sev]
    return f'<span class="badge {cls}">{sev.name}</span>'


def _stack(project_info: dict) -> str:
    st = project_info.get("stack") or ["Unknown"]
    return ", ".join(st) if isinstance(st, list) else str(st)


def render_report_html(result: AuditResult) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    title = f"Repo Audit Report — {html.escape(result.zip_path.name)}"

    all_findings = result.all_findings
    quick = sorted(all_findings, key=lambda x: (x.severity.value, x.project or "", x.title))[:7]

    def item(f: Finding) -> str:
        proj = f" <span class='proj'>({html.escape(f.project or '')})</span>" if f.project else ""
        sug = f"<div class='sug'><em>Suggestion:</em> {html.escape(f.suggestion)}</div>" if f.suggestion else ""
        return (
            f"<li>{_sev_badge(f.severity)} <strong>{html.escape(f.title)}</strong>{proj}"
            f"<div class='msg'>{html.escape(f.message)}</div>{sug}</li>"
        )

    quick_html = (
        "<ul class='findings'>" + "".join(item(f) for f in quick) + "</ul>"
        if quick
        else "<p>✅ Nothing critical found.</p>"
    )

    projects_html: List[str] = []
    for p in result.projects:
        grouped = {}
        for f in p.findings:
            grouped.setdefault(f.category, []).append(f)

        cats = []
        for cat in sorted(grouped.keys()):
            items = "".join(item(f) for f in sorted(grouped[cat], key=lambda x: (x.severity.value, x.title)))
            cats.append(f"<details open><summary>{html.escape(cat)}</summary><ul class='findings'>{items}</ul></details>")

        projects_html.append(
            f"<section class='project'>"
            f"<h3>{html.escape(p.name)}</h3>"
            f"<div class='meta'><span><b>Stack:</b> {html.escape(_stack(p.project_info))}</span>"
            f"<span><b>Score:</b> {p.score}/100</span></div>"
            f"""{''.join(cats)}"""
            f"</section>"
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{title}</title>
<style>
  body {{ font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial; margin: 24px; color: #111; }}
  .card {{ border: 1px solid #e5e5e5; border-radius: 14px; padding: 16px; margin: 12px 0; }}
  h1 {{ margin: 0 0 10px 0; font-size: 26px; }}
  h2 {{ margin: 22px 0 10px 0; font-size: 18px; }}
  h3 {{ margin: 0 0 8px 0; font-size: 18px; }}
  .meta {{ display: flex; gap: 18px; flex-wrap: wrap; color: #333; font-size: 14px; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; margin-right: 8px; border: 1px solid #ddd; }}
  .badge.high {{ background: #ffe9e9; border-color: #ffb3b3; }}
  .badge.med  {{ background: #fff3e2; border-color: #ffd19a; }}
  .badge.low  {{ background: #fffbe0; border-color: #ffe07a; }}
  ul.findings {{ margin: 0; padding-left: 18px; }}
  ul.findings li {{ margin: 10px 0; }}
  .msg {{ margin-top: 4px; color: #222; }}
  .sug {{ margin-top: 4px; color: #444; }}
  .proj {{ color: #555; font-size: 12px; }}
  details {{ margin: 10px 0; }}
  summary {{ cursor: pointer; font-weight: 700; }}
</style>
</head>
<body>
  <h1>Repo Audit Report</h1>
  <div class="card meta">
    <div><b>ZIP:</b> {html.escape(result.zip_path.name)}</div>
    <div><b>Projects detected:</b> {len(result.projects)}</div>
    <div><b>Overall score:</b> {result.score}/100</div>
    <div><b>Generated:</b> {html.escape(now)}</div>
    <div><b>Profile:</b> {html.escape(result.profile)}</div>
    <div><b>HIGH findings present:</b> {"YES" if result.has_high else "NO"}</div>
  </div>

  <div class="card">
    <h2>Quick wins</h2>
    {quick_html}
  </div>

  <div class="card">
    <h2>Projects</h2>
    {''.join(projects_html)}
  </div>

  <div style="color:#666;font-size:12px;margin-top:16px;">
    Safe fixes add missing standard files only (never edit existing source code). Secret scan is heuristic.
  </div>
</body>
</html>
"""
