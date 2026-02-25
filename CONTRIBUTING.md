# Contributing

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
ruff check .
pytest -q
```

## Guidelines
- Keep PRs small and focused
- Prefer conservative heuristics (avoid noisy false positives)
- Add tests for new checks
