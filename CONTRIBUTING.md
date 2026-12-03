# Contributing to ossready

Thanks for helping! Small PRs are very welcome.

## Setup

```bash
git clone https://github.com/YOUR-USER/ossready
cd ossready
pip install -e .
python -m unittest discover -s tests -v
```

## Adding a check

1. Write a function `has_xxx(root: Path) -> bool` in `src/ossready/checks.py`.
2. Add a `Check(...)` entry to `CHECKS` with an id, title, weight and a one-line hint.
3. Add a test in `tests/test_checks.py` covering pass and fail cases.

## Pull requests

- Keep the project dependency-free (standard library only).
- All tests must pass; CI runs them on Python 3.9 to 3.13.
- Describe what changed and why in the PR.

Issues labelled `good first issue` are a friendly place to start. By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
