"""Create missing community-health files. Never overwrites existing files."""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Dict, List

from .checks import (
    has_changelog, has_code_of_conduct, has_contributing, has_gitignore,
    has_issue_templates, has_license, has_pr_template, has_security_policy,
)

MIT = """MIT License

Copyright (c) {year} {author}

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

CONTRIBUTING = """# Contributing

Thanks for helping! Small pull requests are very welcome.

1. Fork the repo and create a branch.
2. Make your change and add or update tests.
3. Run the test suite and make sure it passes.
4. Open a pull request describing what changed and why.

By participating you agree to the Code of Conduct.
"""

COC = """# Code of Conduct

This project follows the Contributor Covenant, version 2.1:
https://www.contributor-covenant.org/version/2/1/code_of_conduct/

Be respectful, welcome newcomers, and accept constructive feedback.
Report unacceptable behavior to the maintainers privately.
"""

SECURITY = """# Security Policy

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's "Report a vulnerability"
button under the Security tab. You can expect an acknowledgement within 7 days.
"""

CHANGELOG = """# Changelog

## [Unreleased]
"""

GITIGNORE = """__pycache__/
*.py[cod]
node_modules/
.venv/
dist/
build/
.DS_Store
"""

BUG = """name: Bug report
description: Something is not working
labels: [bug]
body:
  - type: textarea
    id: what
    attributes:
      label: What happened?
    validations:
      required: true
"""

PR = """## What and why

## Checklist

- [ ] Tests added or updated
"""


def init(root: Path, author: str = "The Authors") -> List[str]:
    """Create missing files. Returns the list of relative paths created."""
    root = Path(root)
    year = datetime.date.today().year
    plan: List[tuple] = [
        (has_license, "LICENSE", MIT.format(year=year, author=author)),
        (has_contributing, "CONTRIBUTING.md", CONTRIBUTING),
        (has_code_of_conduct, "CODE_OF_CONDUCT.md", COC),
        (has_security_policy, "SECURITY.md", SECURITY),
        (has_changelog, "CHANGELOG.md", CHANGELOG),
        (has_gitignore, ".gitignore", GITIGNORE),
        (has_issue_templates, ".github/ISSUE_TEMPLATE/bug_report.yml", BUG),
        (has_pr_template, ".github/PULL_REQUEST_TEMPLATE.md", PR),
    ]
    created: List[str] = []
    for exists, rel, content in plan:
        if exists(root):
            continue
        target = root / rel
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(rel)
    return created


def badge(score: int) -> str:
    """Markdown for a static shields.io badge (no network needed to generate)."""
    color = "brightgreen" if score >= 90 else "yellow" if score >= 60 else "red"
    return f"![ossready score](https://img.shields.io/badge/ossready-{score}%2F100-{color})"
