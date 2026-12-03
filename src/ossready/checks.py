"""The checks ossready runs against a repository directory."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional


@dataclass(frozen=True)
class Result:
    id: str
    title: str
    passed: bool
    weight: int
    hint: str


@dataclass(frozen=True)
class Check:
    id: str
    title: str
    weight: int
    hint: str
    fn: Callable[[Path], bool]


def _find(root: Path, *names: str) -> Optional[Path]:
    """Case-insensitive lookup of a file (any extension) in root, .github/ or docs/."""
    wanted = {n.lower() for n in names}
    for folder in (root, root / ".github", root / "docs"):
        if not folder.is_dir():
            continue
        for p in folder.iterdir():
            if p.is_file() and p.stem.lower() in wanted:
                return p
    return None


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _readme(root: Path) -> Optional[Path]:
    return _find(root, "readme")


def has_readme(root: Path) -> bool:
    p = _readme(root)
    return bool(p) and len(_read(p).strip()) >= 200


def readme_has_install(root: Path) -> bool:
    p = _readme(root)
    return bool(p) and bool(re.search(r"^#{1,6}\s*.*(install|getting started|quick ?start)", _read(p), re.I | re.M))


def readme_has_usage(root: Path) -> bool:
    p = _readme(root)
    return bool(p) and bool(re.search(r"^#{1,6}\s*.*(usage|example|how to)", _read(p), re.I | re.M))


def has_license(root: Path) -> bool:
    p = _find(root, "license", "licence", "copying", "unlicense")
    return bool(p) and len(_read(p).strip()) > 100


def has_contributing(root: Path) -> bool:
    return _find(root, "contributing") is not None


def has_code_of_conduct(root: Path) -> bool:
    return _find(root, "code_of_conduct", "code-of-conduct") is not None


def has_security_policy(root: Path) -> bool:
    return _find(root, "security") is not None


def has_changelog(root: Path) -> bool:
    return _find(root, "changelog", "changes", "history", "news") is not None


def has_ci(root: Path) -> bool:
    wf = root / ".github" / "workflows"
    if wf.is_dir() and any(p.suffix in {".yml", ".yaml"} for p in wf.iterdir()):
        return True
    return any((root / n).exists() for n in (".gitlab-ci.yml", ".circleci", "azure-pipelines.yml", ".travis.yml"))


def has_tests(root: Path) -> bool:
    for name in ("tests", "test", "spec", "__tests__"):
        if (root / name).is_dir():
            return True
    skip = {".git", "node_modules", ".venv", "venv", "__pycache__"}
    for p in root.rglob("*"):
        if skip & set(p.parts):
            continue
        if p.is_file() and re.match(r"(test_.*\.py|.*_test\.(py|go)|.*\.(test|spec)\.[jt]sx?)$", p.name):
            return True
    return False


def has_issue_templates(root: Path) -> bool:
    d = root / ".github" / "ISSUE_TEMPLATE"
    return (d.is_dir() and any(d.iterdir())) or (root / ".github" / "ISSUE_TEMPLATE.md").exists()


def has_pr_template(root: Path) -> bool:
    return _find(root, "pull_request_template") is not None


def has_manifest(root: Path) -> bool:
    return any(
        (root / n).exists()
        for n in ("pyproject.toml", "setup.py", "package.json", "Cargo.toml", "go.mod", "pom.xml", "build.gradle", "Gemfile", "composer.json")
    )


def has_gitignore(root: Path) -> bool:
    return (root / ".gitignore").is_file()


CHECKS: List[Check] = [
    Check("readme", "README with substance", 10, "Add a README.md explaining what the project is and why it exists (200+ chars).", has_readme),
    Check("readme-install", "README explains installation", 6, "Add an 'Installation' or 'Quick start' heading to the README.", readme_has_install),
    Check("readme-usage", "README shows usage", 6, "Add a 'Usage' or 'Examples' section with copy-pasteable snippets.", readme_has_usage),
    Check("license", "OSI-style LICENSE file", 12, "Add a LICENSE file (see choosealicense.com).", has_license),
    Check("contributing", "CONTRIBUTING guide", 8, "Add CONTRIBUTING.md: how to set up, test and submit a PR.", has_contributing),
    Check("coc", "Code of Conduct", 5, "Add CODE_OF_CONDUCT.md (e.g. Contributor Covenant).", has_code_of_conduct),
    Check("security", "Security policy", 7, "Add SECURITY.md describing how to report vulnerabilities privately.", has_security_policy),
    Check("ci", "Continuous integration", 10, "Add a CI workflow that runs tests on every push and PR.", has_ci),
    Check("tests", "Automated tests", 12, "Add a tests/ directory with automated tests.", has_tests),
    Check("manifest", "Package manifest", 6, "Add pyproject.toml / package.json / Cargo.toml so others can depend on you.", has_manifest),
    Check("issue-templates", "Issue templates", 4, "Add .github/ISSUE_TEMPLATE/ forms for bugs and feature requests.", has_issue_templates),
    Check("pr-template", "Pull request template", 3, "Add .github/PULL_REQUEST_TEMPLATE.md.", has_pr_template),
    Check("changelog", "Changelog", 4, "Add CHANGELOG.md so users can follow releases.", has_changelog),
    Check("gitignore", ".gitignore", 3, "Add a .gitignore to keep build artifacts out of the repo.", has_gitignore),
]


def run_checks(root: Path) -> List[Result]:
    root = Path(root)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    return [Result(c.id, c.title, bool(c.fn(root)), c.weight, c.hint) for c in CHECKS]


def score(results: List[Result]) -> int:
    """Weighted score from 0 to 100."""
    total = sum(r.weight for r in results)
    got = sum(r.weight for r in results if r.passed)
    return round(100 * got / total) if total else 0
