# Code taste

Shared by `prune-code`, `judge-pr` and `babysit-pr`. Each rule has an id; every finding cites the id it breaks. **check** names the deterministic check that enforces the rule (templates in `../checks/`); **judge** means a reviewer decides. A check nominates; a reviewer confirms before code changes.

Check names: `ruff:<code>` comes from `checks/ruff/pyproject.toml`; any other name is an oncebitten rule in `checks/oncebitten/<name>/` (ast-grep, native or steer engine).

## Scope

- Exempt vendored and generated files: `vendor/`, `generated/`, lockfiles, `*_pb2.py`, files copied byte for byte from upstream, and paths installed from a registry named in `components.json` (shadcn, `@assistant-ui`). Report nothing in them.
- Repo instructions (AGENTS.md, CLAUDE.md, lint config) override a rule here; say which one won.

## Dead code (D)

| Id | Rule | Enforced by |
|---|---|---|
| D1 | Delete unreferenced code freely: functions, files, exports, dependencies, after a search for dynamic use (strings, registries, entry points, `getattr`, templates, config, hook configs, re-exports through `__init__.py` and `__all__`). | check `ruff:F401`, `ruff:F841`; vulture, knip, deptry nominate |
| D2 | Delete always-true checks and always-on flags; keep the on path inline. Example: `if reports_enabled():` where it always returns `True`. | check `py-constant-return`; judge for flags |
| D3 | Drop defensive checks for states that cannot occur, and wrappers that only forward a call. | judge |
| D4 | Delete commented-out code, debug prints and scratch tests once a feature works. | check `ruff:ERA001`; judge for prints |
| D5 | Delete a test, a user-facing feature, an engine or a route only with a stated reason and approval. | check `existing-test-edit`; judge |
| D6 | Code that docs or tests say is enforced but nothing calls is a latent defect, not dead code: report it as "remove or wire" and get approval. Example: a rate limit the docs promise that no request path checks. | judge |

## Verbose code (V)

| Id | Rule | Enforced by |
|---|---|---|
| V1 | Keep functions short and flat. Split a long one by responsibility into a module, never into a chain of single-use private helpers. | check `ruff:C901`, `ruff:PLR0912`, `ruff:PLR0915`; judge for the split |
| V2 | Define functions at module or class level. Pass state explicitly, or use a class, a pydantic model or a public function in a module. Closures passed to a call (thunks, callbacks), returned (factories, decorator wrappers) or decorated are exempt; duplicated closures fall under S1. | check `py-nested-function` (helpers the enclosing function calls) |
| V3 | Write branches flat: no nested ternaries, no deep `if` chains, no comprehension with more than one condition or loop. Use early returns, `match` or a lookup. | check `py-nested-conditional`, `ts-nested-ternary`, `tsx-nested-ternary`, `ruff:SIM` |
| V4 | Build only what is needed now; stub the rest. Where variation exists, express it as data (config, include lists) over code branches. | judge |
| V5 | Write comments as one line of why. Longer reasoning goes in docs or an ADR; design diagrams live in docs, not docstrings. `#:` attribute docs that cite a source (S6) are exempt. | check `py-comment-block`, `ts-comment-block`, `tsx-comment-block` |
| V6 | Name a function for what it does: `latest_learnings(limit)` over `learnings()`. Name a module for its contents: `result_lists.py` says nothing. | judge |
| V7 | Write prompts as what matters, not steps to follow; state each thing once. | judge |

## Hand-rolled code where a library exists (L)

| Id | Rule | Enforced by |
|---|---|---|
| L1 | Use a maintained library for solved problems: dates, retries, parsing, SQL building, migrations, CLI arguments, tracing. Prefer one already in the project; propose a new dependency and flag it for approval. | check `dependency-change`; judge |
| L2 | Use a library as intended: its built-in features and extension points before a wrapper or a reimplementation. | judge |
| L3 | Model data with types: pydantic or dataclasses at boundaries, pyarrow for tables, instead of hand-built dicts and per-field type checks. | check `py-dict-return`; judge |
| L4 | Keep tabular data in Arrow or NumPy end to end; use pandas only with a stated reason. Filter in the query and batch operations instead of looping in Python. | check `ruff:TID251` (bans `pandas`); judge |
| L5 | Give every script directory a `pyproject.toml`; run tests with `pytest.ini` and a dotenv plugin, hooks with pre-commit or prek. | judge |
| L6 | Use enums for kinds instead of string literals, and reuse the enum that exists. | judge |

## Structure (S)

| Id | Rule | Enforced by |
|---|---|---|
| S1 | Define each thing once: a type, an enum, a check, a component. Reuse what exists before adding. | check `ruff:F811`; jscpd nominates; judge for semantic duplicates |
| S2 | Group code by domain in its own module or package. Keep `__init__.py` to imports and `__all__`; one folder holding everything is a smell. | check `py-init-defs`; import-linter `acyclic_siblings` |
| S3 | Put imports, then constants and types, at the top of a file; functions and classes follow. A constant built from a definition stays below it. | check `ruff:E402`, `ruff:PLC0415`, `py-constants-first` |
| S4 | Handle a cross-cutting concern once (middleware, one gate), not at every call site: a handful of `if feature.enabled` checks, at most. | judge |
| S5 | Move values to settings and merge duplicates; never add one env var per number. | check `ruff:PLR2004` nominates; judge |
| S6 | Justify every tuned value: cite its source or the measurement it came from. | judge (oncebitten example `py-constant-source`) |
| S7 | Ship a new feature off by default; turn it on in dev config. | judge |
| S8 | React: derive state during render, not in `useEffect`; pass data in as props so components stay dumb; never mirror server logic in the client. | check `ts-effect-sets-state`, `tsx-effect-sets-state`; judge |
| S9 | Type every value: no `any`, no `unknown` for a known shape; keep type checks apart from logic. | check `ts-no-explicit-any`, `tsx-no-explicit-any` |
| S10 | Wrap each external service in one thin client module, separate from the workflow that uses it. | judge |

## Process (P)

| Id | Rule | Enforced by |
|---|---|---|
| P1 | One change per PR. Warn at 1,000 changed lines and block at 2,000, lockfiles, generated and vendored files excluded. | check `pr-size` |
| P2 | Weaken, rewrite or delete an existing test only with a stated reason and approval. Keep tests simple: one case per test or `parametrize`, small realistic fixtures, no branching. | check `existing-test-edit`, `py-test-branching` |
| P3 | Cut code by simplifying how it works, never by dropping what it does. | judge |
| P4 | Show proof on every PR: commands with their output, and a screenshot for anything visual. | judge |
| P5 | Ask before costly-to-reverse choices (module boundaries, data model, dependencies) instead of guessing. | judge |

## Resolved conflicts

These rules pull against each other; the resolution above is the rule.

| Tension | Resolution |
|---|---|
| Split big files (V1, S2) vs. chains of private helpers | Split by responsibility into a module (V1). |
| No nested functions (V2) vs. no private-helper chains | Pass state explicitly, or use a class, a pydantic model or a public function (V2). |
| Delete dead code (D1) vs. keep tests and features (D5, P2) | Unreferenced code goes freely; tests, features and routes need a reason and approval (D5). |
| Delete dead code (D1) vs. documented behaviour (D6) | Code that docs or tests claim is enforced is offered as remove or wire, with approval (D6). |
| Build only what is needed (V4) vs. extensibility | No speculative features; variation goes in data, not branches (V4). |
| Use a library (L1) vs. dependency approval | A library already in the project first; a new one is flagged (L1). |
| Short comments (V5) vs. recorded reasons (S6) | One-line why in code; the rest in docs or an ADR (V5). |
| Upstream-standard code vs. vendored copies | Vendored and generated files are exempt (Scope). |
| Values in settings (S5) vs. too many settings | Merge duplicates; no env var per number (S5). |
| One change per PR (P1) vs. a size threshold | Warn at 1,000, block at 2,000 changed lines (P1). |
