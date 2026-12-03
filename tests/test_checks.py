import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from ossready.checks import CHECKS, run_checks, score
from ossready.cli import main

LICENSE_TEXT = "MIT License\n" + "Permission is hereby granted, free of charge. " * 5
README_TEXT = "# Demo\n\n" + "A useful project. " * 20 + "\n## Installation\npip install demo\n## Usage\nrun it\n"


def make_repo(root: Path, files: dict) -> Path:
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return root


class ChecksTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def passed(self, check_id):
        return {r.id: r.passed for r in run_checks(self.root)}[check_id]

    def test_empty_repo_scores_zero(self):
        self.assertEqual(score(run_checks(self.root)), 0)

    def test_full_repo_scores_100(self):
        make_repo(self.root, {
            "README.md": README_TEXT,
            "LICENSE": LICENSE_TEXT,
            "CONTRIBUTING.md": "x",
            "CODE_OF_CONDUCT.md": "x",
            "SECURITY.md": "x",
            "CHANGELOG.md": "x",
            ".gitignore": "x",
            "pyproject.toml": "x",
            "tests/test_a.py": "x",
            ".github/workflows/ci.yml": "x",
            ".github/ISSUE_TEMPLATE/bug.yml": "x",
            ".github/PULL_REQUEST_TEMPLATE.md": "x",
        })
        self.assertEqual(score(run_checks(self.root)), 100)

    def test_short_readme_fails(self):
        make_repo(self.root, {"README.md": "# hi"})
        self.assertFalse(self.passed("readme"))

    def test_readme_sections(self):
        make_repo(self.root, {"README.md": README_TEXT})
        self.assertTrue(self.passed("readme-install"))
        self.assertTrue(self.passed("readme-usage"))

    def test_case_insensitive_and_github_folder(self):
        make_repo(self.root, {"contributing.md": "x", ".github/SECURITY.md": "x"})
        self.assertTrue(self.passed("contributing"))
        self.assertTrue(self.passed("security"))

    def test_stub_license_fails(self):
        make_repo(self.root, {"LICENSE": "MIT"})
        self.assertFalse(self.passed("license"))

    def test_tests_detected_by_filename(self):
        make_repo(self.root, {"src/foo.test.ts": "x"})
        self.assertTrue(self.passed("tests"))

    def test_ids_unique(self):
        ids = [c.id for c in CHECKS]
        self.assertEqual(len(ids), len(set(ids)))

    def test_not_a_directory(self):
        with self.assertRaises(NotADirectoryError):
            run_checks(self.root / "missing")


class CliTest(unittest.TestCase):
    def test_json_and_min_score(self):
        with tempfile.TemporaryDirectory() as d:
            buf = StringIO()
            with redirect_stdout(buf):
                code = main([d, "--json", "--min-score", "50"])
            data = json.loads(buf.getvalue())
            self.assertEqual(data["score"], 0)
            self.assertEqual(code, 1)

    def test_init_creates_files_and_raises_score(self):
        with tempfile.TemporaryDirectory() as d:
            with redirect_stdout(StringIO()):
                main([d, "--init", "--author", "Test"])
            root = Path(d)
            self.assertIn("Test", (root / "LICENSE").read_text())
            self.assertGreater(score(run_checks(root)), 30)

    def test_init_never_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            lic = Path(d) / "LICENSE"
            lic.write_text("custom license " * 20)
            with redirect_stdout(StringIO()):
                main([d, "--init"])
            self.assertTrue(lic.read_text().startswith("custom license"))

    def test_badge(self):
        with tempfile.TemporaryDirectory() as d:
            buf = StringIO()
            with redirect_stdout(buf):
                main([d, "--badge"])
            self.assertIn("img.shields.io/badge/ossready-0%2F100-red", buf.getvalue())

    def test_bad_path(self):
        self.assertEqual(main(["/definitely/not/here"]), 2)


if __name__ == "__main__":
    unittest.main()
