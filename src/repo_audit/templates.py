from __future__ import annotations

from datetime import datetime


def readme_template(project_name: str, stack: str, with_badges: bool = True) -> str:
    badges = ""
    if with_badges:
        badges = (
            "\n"
            "[![CI](https://github.com/<USER>/<REPO>/actions/workflows/ci.yml/badge.svg)]"
            "(https://github.com/<USER>/<REPO>/actions/workflows/ci.yml)\n"
        )
    return f"""# {project_name}{badges}

## Overview
Short description of what this project does.

## Tech stack
- {stack}

## Installation
```bash
# Add install steps here
```

## Usage
```bash
# Add usage examples here
```

## Contributing
See `CONTRIBUTING.md`.

## License
This project is licensed under the MIT License.
"""


def contributing_template() -> str:
    return """# Contributing

Thanks for contributing!

## Setup
- Install dependencies
- Run tests before opening a PR

## Code style
- Keep changes small and focused
- Add/adjust tests when relevant
"""


def security_md_template() -> str:
    return """# Security Policy

If you find a security issue, please do not open a public issue.
Contact the maintainers privately.
"""


def codeowners_template() -> str:
    return """# Code owners
* @your-github-handle
"""


def editorconfig_template() -> str:
    return """root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
indent_style = space
indent_size = 2
trim_trailing_whitespace = true

[*.py]
indent_size = 4
"""


def mit_license_template(owner: str = "Copyright (c)", year: str | None = None) -> str:
    y = year or str(datetime.now().year)
    return f"""MIT License

{owner} {y}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def gitignore_python() -> str:
    return """__pycache__/
*.py[cod]
.venv/
dist/
build/
*.egg-info/
.pytest_cache/
.coverage
.env
"""


def gitignore_node() -> str:
    return """node_modules/
dist/
build/
.env
.DS_Store
"""


def gitignore_generic() -> str:
    return """# Generic
.DS_Store
Thumbs.db
.env
.venv/
__pycache__/
node_modules/
dist/
build/
"""


def github_actions_python_ci() -> str:
    return """name: CI

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]" || pip install -e .
      - name: Run tests
        run: |
          python -m pytest -q
"""


def github_actions_node_ci() -> str:
    return """name: CI

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: "npm"
      - name: Install
        run: npm ci
      - name: Test
        run: npm test --if-present
      - name: Lint
        run: npm run lint --if-present
"""
