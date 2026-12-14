# Checks: run, install, retire

The templates in `../checks/` enforce the **check** rules of `code-taste.md`. Run them from the skill folder during a survey; install them into a repository only with the user's approval, because they change its lint config and gate.

## Run without installing

| Tool | Command (from the target repository) |
|---|---|
| ruff | `python <skill>/scripts/ruff_survey.py <paths>`: the fragment's codes and settings as `--select` and `--config key = value` on top of the repo's config. Never pass the fragment as `--config <file>`: ruff 0.17 then adds its default rules and drops the repo's line length, `src` and per-file ignores. `--select` also resets the repo's `ignore`; a code the repo ignores on purpose is a repo rule that wins |
| ast-grep | `ast-grep scan --rule <skill>/checks/oncebitten/<id>/check.yml <paths>`, once per rule with a `check.yml`; `uvx --from ast-grep-cli ast-grep` when it is not installed. A rule scans only its language's files: `ts-*` rules read `.ts`, `tsx-*` rules read `.tsx`, so run both |
| pr-size, existing-test-edit, dependency-change | PR mode only. `pr-size`: run the `command` from its `rule.toml` in the repository root. The other two are steer rules: match the PR's changed files against their `[steer.trigger] paths` |
| vulture | `uvx vulture --min-confidence 60 <package>`; candidates only. 80 misses most real dead functions, and 60 is noisy, so the dynamic-use search decides |
| deptry | `uv run --frozen --with deptry python -m deptry . --known-first-party <package>`, inside the project venv; `uvx deptry .` outside it reports hundreds of false issues |
| knip, jscpd | through the repo's package runner (`pnpm dlx` in a pnpm repo, else `npx`): `knip --reporter compact`, `jscpd --min-tokens 50 <src>`; candidates only |

All are free and local. Skip a tool the stack does not use, and say which ran. On Windows, where an endpoint policy blocks new `.exe` launchers, run a Python tool as `python -m <tool>`, or run the tools in a Linux container.

## Install into a repository

Ask first, listing the files each step changes. Then:

1. **ruff**: merge `checks/ruff/pyproject.toml` into the target's ruff config. Add codes with `extend-select`; keep the target's own `select`, `ignore` and per-file ignores. Run ruff once and report the count per code; suppress existing violations with the target's baseline method or a per-file ignore, never with a blanket `noqa`.
2. **oncebitten rules**: copy each wanted rule directory from `checks/oncebitten/` into `.oncebitten/rules/`. Leave out rules for languages the repo does not use. Narrow `ignores` to the repo's vendored and generated paths.
3. Prove each rule: `oncebitten replay <id>` writes `proof.json` for ast-grep and steer rules; native rules (`pr-size`) need none. Commit `proof.json`.
4. Turn a rule on by setting `status = "active"` in its `rule.toml`, then `oncebitten rules sync` and commit `.oncebitten/rules.lock`.
5. Record today's violations with `oncebitten baseline update`, so the gate blocks only new ones.
6. Add the gate to `.pre-commit-config.yaml`, pinned (oncebitten `docs/install.md`, section "Teams"):

   ```yaml
   - repo: https://github.com/bcmyguest/oncebitten
     rev: v<version>
     hooks:
       - id: oncebitten-gate-python
   ```

   Then `pre-commit install --hook-type pre-push` (or `prek install --hook-type pre-push`).

## Keep oncebitten installed and current

Needed to install the checks (step 6), not for a survey. Install and update without asking; this touches the agent host, not the repository. The mechanism is oncebitten's own (`docs/install.md`, section "How the plugins work"):

- **Agent host**: install the oncebitten plugin when `oncebitten --version` fails. Claude Code: `claude plugin marketplace add bcmyguest/oncebitten` then `claude plugin install oncebitten@oncebitten`; Codex, Copilot CLI, Cursor and pi have their own lines in `docs/install.md`, section "Agent plugins". The plugin ships a version-pinned launcher. Its `SessionStart` hook runs the launcher once, which downloads the matching release binary with a SHA-256 check and never blocks the session.
- **Updates**: run `claude plugin update oncebitten@oncebitten` (in a session, `/plugin marketplace update oncebitten`), or turn on auto-update for the marketplace under Marketplaces in `/plugin`. The new launcher pins the new version and the next `SessionStart` downloads it.
- **Repository gate**: the pinned `rev` above. Bump it with `pre-commit autoupdate --repo https://github.com/bcmyguest/oncebitten` (or `prek autoupdate`) as its own commit.
- **No plugin host** (opencode, CI): install the command line from `docs/install.md`, section "Command line" (`uv tool install oncebitten`, `npm install -g oncebitten`, `install.sh` or `install.ps1`), then `oncebitten hooks install --host <host> --scope user`. Never run `hooks install` for a host whose plugin is installed: each event would be captured twice.
- The launcher is a POSIX `sh` script; on Windows it needs Git Bash, else use `install.ps1`. When the OS blocks the downloaded binary, run the release in a container and say so.

## Track and retire rules

oncebitten `stats` shows the funnel from signals to accepted rules, not per-rule firings, so keep a ledger in the target repository: `.prune-code/ledger.tsv`, one row per finding the user decided.

```
date	rule	check	item	outcome
2026-12-11	V2	py-nested-function	src/report/build.py:41	accepted
```

`outcome` is `accepted`, `rejected` or `reverted`. A rule with five or more decided findings and more than half rejected is noisy: propose to retire it.

- An oncebitten rule: `oncebitten rules retire <id> --reason "<why>"`; for noise confined to some paths, `oncebitten exception add <id> --paths <glob> --reason <why> --expires <date>` instead.
- A ruff code: drop it from `extend-select`.
- A judge rule: propose the edit to `code-taste.md` upstream, with the ledger rows as evidence.
