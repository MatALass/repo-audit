# repo-audit-zip (Ultimate)

Audit **any developer project ZIP** (multi-stack + monorepo) and get:
- Markdown report (default)
- JSON report
- HTML report (pretty + shareable)
- Optional safe fixes (add standard missing files only)
- Optional Streamlit UI (drag & drop)

## Install
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -q
```

## CLI
```bash
repo-audit project.zip
repo-audit project.zip --format html -o report.html
repo-audit project.zip --format json -o report.json

# Deep monorepo scan
repo-audit project.zip --deep

# Profiles
repo-audit project.zip --profile default
repo-audit project.zip --profile strict --strict

# Config
repo-audit project.zip --config repo-audit.yml
repo-audit project.zip --deep --profile strict
```

## Safe fixes
```bash
repo-audit project.zip --fix-safe --extras --out-zip improved.zip
```

## UI (drag & drop)
```bash
pip install -e ".[ui]"
streamlit run app.py
```

## Configuration (repo-audit.yml)
You can tune scoring, ignore paths, enabled plugins, and thresholds.
See `repo-audit.example.yml`.
