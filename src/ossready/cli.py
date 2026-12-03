"""Command-line interface for ossready."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .checks import run_checks, score
from .scaffold import badge, init


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ossready",
        description="Audit a repository for open-source community health basics.",
    )
    p.add_argument("path", nargs="?", default=".", help="repository directory (default: current)")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--min-score", type=int, default=0, metavar="N", help="exit 1 if score is below N (for CI)")
    p.add_argument("--init", action="store_true", help="create missing LICENSE, CONTRIBUTING, SECURITY, templates... (never overwrites)")
    p.add_argument("--author", default="The Authors", help="copyright holder used by --init for the LICENSE")
    p.add_argument("--badge", action="store_true", help="print a README badge (markdown) with your score")
    p.add_argument("--version", action="version", version=f"ossready {__version__}")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if not Path(args.path).is_dir():
            raise NotADirectoryError(args.path)
        if args.init:
            for rel in init(Path(args.path), args.author):
                print(f"created {rel}")
        results = run_checks(Path(args.path))
    except NotADirectoryError as e:
        print(f"ossready: not a directory: {e}", file=sys.stderr)
        return 2

    total = score(results)

    if args.badge:
        print(badge(total))
        return 1 if total < args.min_score else 0

    if args.json:
        print(json.dumps({
            "score": total,
            "checks": [r.__dict__ for r in results],
        }, indent=2))
    else:
        for r in results:
            print(f"[{'PASS' if r.passed else 'FAIL'}] {r.title}")
            if not r.passed:
                print(f"       -> {r.hint}")
        print(f"\nScore: {total}/100")

    return 1 if total < args.min_score else 0
