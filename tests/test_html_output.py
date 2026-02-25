from pathlib import Path
import zipfile

from repo_audit.audit import audit_zip
from repo_audit.report_html import render_report_html


def test_html_report(tmp_path: Path):
    project = tmp_path / "proj"
    project.mkdir()
    (project / "index.html").write_text("<html></html>", encoding="utf-8")

    zpath = tmp_path / "proj.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(project / "index.html", arcname="proj/index.html")

    result = audit_zip(zpath, deep=False, profile="default", config_path=None)
    html = render_report_html(result)
    assert "<html" in html.lower()
    assert "Repo Audit Report" in html
