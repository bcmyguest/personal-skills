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
| Style and personal preferences | Live in bcmyguest/claude-memory, with `writing-with-clarity`; not in method skills |
| Slice orchestration | No skill: bcmyguest/wteam does it and appears as an external node |
| Independent review | Thin host-neutral skill; its wteam phase (`artifact-review`) ships as phase and role files in `wteam/phases/` and `wteam/roles/`, not as wteam code |
| Agent-pipeline tuning | Folded into wteam's `refine` skill, generalised beyond wteam runs |
| Workflow source | Hand-written wteam teams, `wteam/teams/<name>/team.dot`, imported by `scripts/install-wteam.sh` (copy, overwriting); hand-offs outside teams are each skill's `## Next`. The generated chain docs (`CHAINS.md`, `chains/routing.md`, `scripts/chains.py`) were removed in November 2026 |
| Which workflows are teams | `change` (a defect, a port, or a UI match; the planner sets each ticket's `Skill:`) and `experiment` (plan, spend gate, run, report; a ticket whose results exist starts at `report`). Decisions are settled with the user during the wteam skill's intake, before planning, and `brief-agent` stays a skill with no team |
| Multi-step teams | One worker node per step (wteam steps); the ticket commits once after the last step. A worker step may set `continue=true` to keep the previous step's session while it fits; reviewers always run as separate agents |
| Decisions inside a team | The `decide` step asks its round by `wteam block`; answers return as a `wteam requeue --note`, which resumes the same step |
| Team node prompts | wteam appends a node's `prompt=` to the agent's role prompt, keeping the verdict protocol |

## Choices, 2026-12-03 (babysit-pr)

| Question | Decision |
| --- | --- |
| Machine checks before reading threads | Step 3 runs the repo's verify command and the oncebitten gate first; gate results sort into the existing buckets and need no thread reply |
| Proof of a pass | Step 4 records verify in the PR description between `harness:verify` markers before each push; merge-ready needs the recorded sha to equal the head sha and `exit=0` |
| Roundup answers as rules | A general rule in an answer goes to `oncebitten:new-rule`, or to the report as a proposed rule |

## Tests

Existing tests are protected. A test an agent added in the current change may be removed
when it tests the wrong thing (`audit-agent-diff`, rule 4).

## Not done

No paid or comparative model evaluation was run on these skills; nothing measured how often a
host picks the right skill.
