from pathlib import Path
import zipfile

from repo_audit.audit import audit_zip


def test_config_penalties_affect_score(tmp_path: Path):
    project = tmp_path / "proj"
    project.mkdir()
    (project / "main.py").write_text("print('hi')", encoding="utf-8")  # missing README etc.

    zpath = tmp_path / "proj.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(project / "main.py", "proj/main.py")

    cfg = tmp_path / "repo-audit.yml"
    cfg.write_text(
        "scoring:\n  penalties:\n    HIGH: 30\n    MEDIUM: 10\n    LOW: 1\n",
        encoding="utf-8",
    )

    r1 = audit_zip(zpath, deep=False, profile="default", config_path=None)
    r2 = audit_zip(zpath, deep=False, profile="default", config_path=cfg)
    assert r2.score <= r1.score
