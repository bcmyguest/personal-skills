"""Each ast-grep check fires on its bad fixture and stays quiet on its fixed one."""

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

CHECKS = Path(__file__).resolve().parent.parent / "checks" / "oncebitten"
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


class AstGrepChecks(unittest.TestCase):
    def test_fixtures(self) -> None:
        rules = sorted(CHECKS.glob("*/check.yml"))
        self.assertTrue(rules)
        for rule in rules:
            fixtures = rule.parent / "fixtures"
            with self.subTest(rule=rule.parent.name):
                self.assertTrue(matches(rule, next(fixtures.glob("bad.*"))))
                self.assertEqual(matches(rule, next(fixtures.glob("fixed.*"))), [])


if __name__ == "__main__":
    sys.exit(unittest.main())
