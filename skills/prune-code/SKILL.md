---
name: prune-code
argument-hint: "[pr-link | pr-number | repo-path]"
description: >-
  Survey a PR or repository for code to cut: dead code, verbose code,
  hand-rolled code a library covers, and structure. Report rated candidates
  with evidence and stop; after approval, remove or rewrite one item per
  commit, with checks and an independent reviewer after each. Ships the shared
  code-taste rules that judge-pr and babysit-pr load, and their checks. Use
  when asked to prune, slim, clean up, or remove dead or verbose code.
---
# Prune code

Find what the code no longer needs and what is longer than it should be, prove each candidate, then cut it one commit at a time. The survey changes nothing. The rules live in [`references/code-taste.md`](references/code-taste.md); every finding cites a rule id from it.

## 1. Find the target

The argument names it:

- **A PR link or number**: that PR. Work on its head branch (a separate worktree with uncommitted work in the tree). Scope: the files the PR changes.
- **A repository path**: that repository. Scope: the whole tree, hot spots first (`git log --since=6.months --format= --name-only | grep -Fxf <(git ls-files) | sort | uniq -c | sort -rn | head -30`; the filter drops paths that no longer exist).
- **Nothing**: the open PR whose head is the current branch; with none, the current repository.

Pick the forge CLI from the remote host as `babysit-pr` does (`gh`, `glab`, `az repos`).

## 2. Prepare

1. Read `references/code-taste.md` and the repo's own instructions (AGENTS.md, CLAUDE.md, lint config). Repo instructions win over a taste rule; say which.
2. Run the repo's tests, lint and type check once. Record what fails before you touch anything.
3. Run the check templates from the skill folder, without installing them ([`references/checks.md`](references/checks.md#run-without-installing)): ruff, the ast-grep rules, and the dead-code nominators (vulture, knip, deptry, jscpd) that fit the stack. The survey needs ast-grep, not oncebitten. In PR mode only, also run `pr-size`, and match the PR's changed files against the path globs of `existing-test-edit` and `dependency-change`; a repository has no diff for them.
4. List vendored, generated and registry-installed paths (Scope in `code-taste.md`); they are exempt from every phase.
5. List the open PRs and the files each changes (`gh pr list`, or `git diff --name-only <base>...<branch>` per branch).

## 3. Survey, then stop

Build one report with four sections, one per category:

| Category | Rules | Typical evidence |
|---|---|---|
| Dead code | D1-D6 | nominator output plus the dynamic-use search |
| Verbose code | V1-V7 | check output, line counts before and after |
| Hand-rolled code | L1-L6 | the library or the project dependency that covers it |
| Structure | S1-S10 | duplicates, misplaced code, import graph |

For each candidate give: a number, the rule id, `file:line`, the evidence, the lines it saves, a rating, and the open PRs that edit its file:

- **Strong**: no behaviour changes, and one of: a check fired; a nominator (vulture, knip, deptry, jscpd) flagged it and the dynamic-use search found no use; for a judge-only rule, the report quotes the proof (the duplicate it repeats, the library call that replaces it, every caller of the code).
- **Worth exploring**: the rule fits, but the change needs a design choice or touches a public surface.
- **Speculative**: a judgement call; say what would confirm it.

Rules for the survey:

- **Dead-code tools only nominate.** Static "unused" verdicts are mostly wrong on dynamic code: one study found 113 of 123 "unreachable" Python functions did run. For every removal candidate, search for dynamic use (string references, registries, entry points, `getattr`, decorators, templates, config, hook configs such as `.pre-commit-config.yaml` and `prek.toml`, docs) and record the search and its result. Check re-exports through `__init__.py` and `__all__` too: they hide dead code from vulture.
- **Docs or tests claim it, nothing calls it** (D6): report "remove or wire", never a plain cut, and get approval.
- **An open PR edits the file**: defer the candidate, or name the PR and coordinate with its author before cutting.
- A category with nothing to cut says "nothing found". Do not pad.
- Structure lists candidates only; the user picks at most one per run.
- Flag anything that removes a test or a user-facing feature, adds a dependency, or changes a public API: each needs its own approval.
- End with the checks not yet installed in the repo and offer to install them (step 6).

Ask the user to approve by number per category, or `all strong`. **Stop here until they answer.**

## 4. Guardrails

These hold for every change:

1. One item per commit, with its imports, docs and only-its tests.
2. Never weaken or delete an existing test without a stated reason and approval (P2). A test that covered only removed code goes with that code, named in the commit.
3. Never drop a user-facing feature, engine or route without approval (D5).
4. Touch no vendored or generated file.
5. Every commit message names the rule id and, for removals, the dynamic-use search.
6. Behaviour stays the same. Where coverage is thin, add a characterization test first, in its own commit.

## 5. Apply what was approved

**Branches**

- **Given a PR**: add commits to its head branch.
- **Given a repository**: one branch per category, `prune/dead`, `prune/verbose`, `prune/library`, `prune/structure`. Stack them in that order when the forge accepts a PR whose base is another branch (GitHub, GitLab and Azure DevOps do); otherwise branch each from the default branch.

**Per item**

1. Make the change and commit it.
2. Run the tests, lint and type check. A new failure: revert the commit, mark the item failed, move on.
3. Hand the commit to a fresh reviewer subagent with only: the diff, the item's claim, its rule id, and the dynamic-use search. It must repeat the search itself, re-run the named tests, confirm no kept test lost an assertion and no unrelated file changed, and return **promote** or **decline** with where. It does not edit code.
4. On decline, fix and resubmit, at most three times; then revert and report the item as declined.

**Structure** runs only for the one approved candidate. Settle its design questions with the user first (`resolve-design-decisions`), then apply it as a series of moves, one per commit, with the same per-item loop.

Push nothing until the user says so.

## 6. Install the checks (with approval)

Installing changes the repo's lint config and gate, so ask first and list the files. Make sure oncebitten is installed and current ([`references/checks.md`](references/checks.md#keep-oncebitten-installed-and-current)). Then follow [`references/checks.md`](references/checks.md#install-into-a-repository): merge the ruff fragment, copy the wanted oncebitten rules, prove them with `oncebitten replay`, activate, baseline today's violations, and pin the gate in `.pre-commit-config.yaml`. Commit it as its own change, on its own branch in repository mode.

## 7. Report

1. A table: item, rule id, commit SHA, reviewer verdict, checks run and their result, lines removed.
2. Items failed or declined, with the reason.
3. Totals: lines removed and added per category.
4. Append each decided finding to the ledger, `.prune-code/ledger.tsv`, and name any rule now noisy enough to retire ([`references/checks.md`](references/checks.md#track-and-retire-rules)).

## Next

- `judge-pr` (transition): a cold verdict on the prune branches.
- `land-change` (transition): push and open the PRs.
- `babysit-pr` (transition): carry the PRs through review.
