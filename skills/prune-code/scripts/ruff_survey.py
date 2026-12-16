"""Run ruff with only the fragment's codes and settings, on top of the target repository's config."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tomllib
from collections.abc import Iterator
from pathlib import Path

FRAGMENT = Path(__file__).resolve().parent.parent / "checks" / "ruff" / "pyproject.toml"


def ruff_command() -> list[str]:
    if found := shutil.which("ruff"):
        return [found]
    if importlib.util.find_spec("ruff"):
        return [sys.executable, "-m", "ruff"]
    return ["uvx", "ruff"]


def toml_value(value: object) -> str:
    match value:
        case dict():
            return (
                "{ "
                + ", ".join(
                    f"{json.dumps(k)} = {toml_value(v)}" for k, v in value.items()
                )
                + " }"
            )
        case list():
            return "[" + ", ".join(toml_value(v) for v in value) + "]"
        case _:
            return json.dumps(value)


def leaves(prefix: str, table: dict) -> Iterator[str]:
    for key, value in table.items():
        dotted = f"{prefix}.{json.dumps(key)}" if prefix else json.dumps(key)
        if isinstance(value, dict):
            yield from leaves(dotted, value)
        else:
            yield f"{dotted} = {toml_value(value)}"


def survey_args(fragment: Path = FRAGMENT) -> list[str]:
    ruff = tomllib.loads(fragment.read_text(encoding="utf-8"))["tool"]["ruff"]
    lint = dict(ruff.pop("lint"))
    codes = lint.pop("extend-select")
    overrides = [
        f"lint.extend-per-file-ignores = {toml_value(lint.pop('per-file-ignores', {}))}"
    ]
    overrides += [*leaves("", ruff), *leaves("lint", lint)]
    args = [
        "check",
        "--no-fix",
        "--output-format",
        "concise",
        "--select",
        ",".join(codes),
    ]
    for override in overrides:
        args += ["--config", override]
    return args


if __name__ == "__main__":
    sys.exit(
        subprocess.run(
            [*ruff_command(), *survey_args(), *sys.argv[1:]], check=False
        ).returncode
    )
