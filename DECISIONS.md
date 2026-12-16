# Decisions: method skills and wteam teams

Why the method skills (`diagnose-failure` … `write-evidence-report`) and the wteam
teams look the way they do. Settled with the owner in question rounds, November 2026.

## Evidence

The skills were recovered from the owner's own requests to coding agents (Claude Code,
Codex, Cursor), their instruction files, plan documents, and existing skills, sampled
across about ten projects. Delegated prompts written by agents, host-injected text, and
benchmark sandboxes were excluded. Session references and project details stay in a
private evidence directory outside this repo. Each rule in a skill was seen in that
evidence or stated in the owner's instructions.

Not covered: the agents' side of the transcripts in depth, PR review threads, and work on
other machines or in ticket systems. Treat the method skills as a first cut on that basis.

## Choices

| Question | Decision |
| --- | --- |
| Separate fast and strict debugging skills | Fold both into `diagnose-failure`; `fast-hypothesis` and `reproduce-bug` are retired |
| Session handoff | `brief-agent` replaces baton's `handoff`/`pickup` for this library |
| Experiments | Split into `plan-experiment` (no spend) and `run-experiment` (spend within the plan) |
| Diff audit versus landing | Two skills: `audit-agent-diff` reports, `land-change` performs external actions |
| When to ask the user | Only before steps that are costly to reverse, paid, destructive, or scope-changing |
| Style and personal preferences | Writing rules live in bcmyguest/claude-memory, with `writing-with-clarity`. Code-taste rules ship with `prune-code` in `references/code-taste.md`, so `judge-pr` and `babysit-pr` load the same file (changed December 2026) |
| Slice orchestration | No skill: bcmyguest/wteam does it and appears as an external node |
| Independent review | Thin host-neutral skill; its wteam phase (`artifact-review`) ships as phase and role files in `wteam/phases/` and `wteam/roles/`, not as wteam code |
| Agent-pipeline tuning | Folded into wteam's `refine` skill, generalised beyond wteam runs |
| Workflow source | Hand-written wteam teams, `wteam/teams/<name>/team.dot`, imported by `scripts/install-wteam.sh` (copy, overwriting); hand-offs outside teams are each skill's `## Next`. The generated chain docs (`CHAINS.md`, `chains/routing.md`, `scripts/chains.py`) were removed in November 2026 |
| Which workflows are teams | `change` (a defect, a port, or a UI match; the planner sets each ticket's `Skill:`) and `experiment` (plan, spend gate, run, report; a ticket whose results exist starts at `report`). Decisions are settled with the user during the wteam skill's intake, before planning, and `brief-agent` stays a skill with no team |
| Multi-step teams | One worker node per step (wteam steps); the ticket commits once after the last step. A worker step may set `continue=true` to keep the previous step's session while it fits; reviewers always run as separate agents |
| Decisions inside a team | The `decide` step asks its round by `wteam block`; answers return as a `wteam requeue --note`, which resumes the same step |
| Team node prompts | wteam appends a node's `prompt=` to the agent's role prompt, keeping the verdict protocol |

## prune-code (December 2026)

Evidence: the owner's PR review comments and session requests (October to December 2026), the owner's 2020-2022 repositories, and published prior art on refactoring agents and dead-code detection. The evidence stays private; `code-taste.md` keeps only portable, generic rules.

| Question | Decision |
| --- | --- |
| Where taste rules live | `skills/prune-code/references/code-taste.md` is the source; `judge-pr` and `babysit-pr` ship identical copies in their own `references/`, because `npx skills update` updates only installed skills and a sibling-folder path breaks where `prune-code` is absent. `scripts/check-taste-copies.sh` (a pre-commit hook) fails when a copy differs |
| Prose or checks | Every rule a machine can check becomes a check: ruff selections, ast-grep rules and oncebitten rules, shipped as templates in `skills/prune-code/checks/`. The rest stay judge rules |
| Installing checks | Into a target repository only with approval, since they change its lint config and gate. oncebitten itself installs and updates through its plugin's version-pinned launcher, without asking, and only for that step: the survey needs ast-grep alone |
| Skill shape | One skill with four categories (dead, verbose, hand-rolled, structure); structure needs approval of one chosen candidate |
| Flow | Survey with Strong / Worth exploring / Speculative ratings, then stop. After approval: one branch per category (stacked where the forge allows), or the given PR's branch; one item per commit |
| Dead-code tools | Nominate only. Each removal needs a dynamic-use search and a reviewer subagent that repeats it |
| Rule pruning | A ledger in the target repository counts accepted and rejected findings per rule; noisy rules are retired |

The conflict resolutions in `code-taste.md` ("Resolved conflicts") are first guesses, pending the owner's review: split into modules rather than private-helper chains; no nested helpers (closures passed to a call, returned or decorated stay); unreferenced code goes freely while tests, features and routes need approval; variation as data; a project dependency before a new one; one-line why-comments; vendored and generated files exempt; merged settings rather than one env var per number; PR size warns at 1,000 and blocks at 2,000 changed lines.

The first field report, a repository-mode survey of one production repository, corrected the checks: ruff runs the fragment's codes with `--select` on top of the repo's config; every TypeScript rule has a `tsx-*` twin; `py-comment-block` fires once per block; `py-nested-function` fires only on helpers the enclosing function calls; `py-constant-return` and `py-constants-first` lost their false positives. It also added D6 (documented but unwired code), the open-PR column, and the Strong rating for nominated and judge-only candidates.

## Tests

Existing tests are protected. A test an agent added in the current change may be removed
when it tests the wrong thing (`audit-agent-diff`, rule 4).

## Not done

No paid or comparative model evaluation was run on these skills; nothing measured how often a
host picks the right skill.
