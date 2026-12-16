"""Each check fires on its bad fixture and stays quiet on its fixed fixture and corpus."""

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from ruff_survey import ruff_command, survey_args

CHECKS = Path(__file__).resolve().parent.parent / "checks"
AST_GREP = (
    [shutil.which("ast-grep")]
    if shutil.which("ast-grep")
    else ["uvx", "--from", "ast-grep-cli", "ast-grep"]
)


def matches(rule: Path, target: Path) -> list[dict]:
    out = subprocess.run(
        [*AST_GREP, "scan", "--rule", str(rule), "--json=compact", str(target)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if out.returncode not in (0, 1):
        raise RuntimeError(out.stderr)
    return json.loads(out.stdout or "[]")


def ruff_codes(target: Path) -> list[str]:
    out = subprocess.run(
        [*ruff_command(), *survey_args(), target.name],
        cwd=target.parent,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if out.returncode not in (0, 1):
        raise RuntimeError(out.stderr)
    return [
        line.split()[1]
        for line in out.stdout.splitlines()
        if line.startswith(f"{target.name}:")
    ]


class AstGrepChecks(unittest.TestCase):
    def test_fixtures(self) -> None:
        rules = sorted(CHECKS.glob("oncebitten/*/check.yml"))
        self.assertTrue(rules)
        for rule in rules:
            clean = [
                *rule.parent.glob("fixtures/fixed.*"),
                *rule.parent.glob("corpus/*"),
            ]
            with self.subTest(rule=rule.parent.name):
                self.assertTrue(matches(rule, next(rule.parent.glob("fixtures/bad.*"))))
                for path in clean:
                    self.assertEqual(matches(rule, path), [], path.name)

    def test_comment_block_fires_once_per_block(self) -> None:
        for rule in sorted(CHECKS.glob("oncebitten/*-comment-block/check.yml")):
            with self.subTest(rule=rule.parent.name):
                self.assertEqual(
                    len(matches(rule, next(rule.parent.glob("fixtures/bad.*")))), 1
                )


class RuffFragment(unittest.TestCase):
    def test_fixtures_report_only_fragment_codes(self) -> None:
        args = survey_args()
        selected = tuple(args[args.index("--select") + 1].split(","))
        codes = ruff_codes(CHECKS / "ruff" / "fixtures" / "bad.py")
        self.assertTrue(codes)
        for code in codes:
            self.assertTrue(code.startswith(selected), code)
        self.assertEqual(ruff_codes(CHECKS / "ruff" / "fixtures" / "fixed.py"), [])


if __name__ == "__main__":
    sys.exit(unittest.main())
