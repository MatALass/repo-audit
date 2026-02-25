from pathlib import Path
import zipfile

from repo_audit.audit import audit_zip


def test_deep_finds_multiple_projects(tmp_path: Path):
    # monorepo with two projects
    root = tmp_path / "mono"
    (root / "pyproj").mkdir(parents=True)
    (root / "nodeproj").mkdir(parents=True)
    (root / "pyproj" / "pyproject.toml").write_text("[project]\nname='x'\nversion='0.1.0'\n", encoding="utf-8")
    (root / "nodeproj" / "package.json").write_text('{"name":"n","version":"1.0.0"}', encoding="utf-8")

    zpath = tmp_path / "mono.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in root.rglob("*"):
            if p.is_file():
                z.write(p, p.relative_to(tmp_path).as_posix())

    result = audit_zip(zpath, deep=True, profile="default", config_path=None)
    assert len(result.projects) >= 2
