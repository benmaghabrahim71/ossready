# ossready: open-source repo health check and community files generator

**Check your GitHub repo's community health in one command, then auto-create the missing LICENSE, CONTRIBUTING, SECURITY.md, Code of Conduct, issue templates and PR template.** Zero dependencies, pure Python, works on any language.

`ossready` is a repository linter for open-source maintainers. It scores your project from 0 to 100 against the checklist that GitHub's community standards and adopters look for, tells you exactly what's missing, and can fix most of it for you.

## Installation

```bash
pip install ossready
```

Requires Python 3.9+. Or run from source: `git clone https://github.com/YOUR-USER/ossready && cd ossready && pip install -e .`

## Usage

```bash
ossready                    # audit the current directory
ossready --init --author "Your Name"   # create missing files (never overwrites)
ossready --badge            # print a README badge with your score
ossready --min-score 80     # exit 1 if score < 80 (for CI)
ossready --json             # machine-readable output
```

Example:

```
$ ossready
[PASS] README with substance
[FAIL] Security policy
       -> Add SECURITY.md describing how to report vulnerabilities privately.
Score: 72/100

$ ossready --init --author "Ada Lovelace"
created SECURITY.md
created .github/PULL_REQUEST_TEMPLATE.md
```

### Add a badge to your README

```bash
ossready --badge
```

prints Markdown like `![ossready score](https://img.shields.io/badge/ossready-92%2F100-brightgreen)` to paste into your README.

### GitHub Action

```yaml
- uses: actions/checkout@v4
- uses: YOUR-USER/ossready@v0.2.0
  with:
    min-score: 80
```

## What it checks

README (substance, install, usage) · LICENSE · CONTRIBUTING · CODE_OF_CONDUCT · SECURITY · CI · tests · package manifest · issue templates · PR template · CHANGELOG · .gitignore. Weights live in [`src/ossready/checks.py`](src/ossready/checks.py).

## Why

Maintainers lose contributors and adopters when a repo lacks a license, security policy or contribution guide. Most linters check code; `ossready` checks the project around the code.

## Contributing

New checks, language-specific rules and bug reports are welcome, see [CONTRIBUTING.md](CONTRIBUTING.md). Adding a check is one function plus one line, a good first contribution.

## License

[MIT](LICENSE)
