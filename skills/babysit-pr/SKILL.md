---
name: babysit-pr
argument-hint: "[pr-link | pr-number]"
description: >-
  Keep an open PR or MR on GitHub, GitLab, or Azure DevOps merge-ready until it
  merges, goes idle, or hits a time cap: fix mechanical review comments in batches, round up design-level
  ones as questions, resolve clear conflicts, fix failing CI jobs, and restack
  dependent PRs. Use when the user asks to babysit, shepherd,
  or address review comments on a PR or MR.
---
# Babysit a PR

Your job is to get this PR **merge-ready** and keep it there: mergeable with its base, every job green, every review thread triaged, and a verify record in the description naming the head with `exit=0`. Run a **pass** (steps 3 to 8), wait for the PR to change, and run another, until a stop condition in step 9 holds. "Pushed a fix, CI is running" is not an end state: watch the run to completion. Merging is the user's call.

## 1. Find the PR and the forge

The argument names the PR:

- **A link**: the host picks the forge, the path gives the repository and the number. Work in a local checkout of that repository; when the current directory is another repository, find the checkout or ask where it is.
- **A number**: that PR or MR in the current repository.
- **Nothing**: the open PR whose head is the current branch. With no open PR for the branch, say so and stop.

Check out the PR's head branch before the first pass; with uncommitted work in the tree, use a separate worktree.

Pick the CLI from the link's host, else the `origin` remote host:

| Host | CLI |
| --- | --- |
| `github.com` | `gh` |
| `gitlab.*` | `glab` |
| `dev.azure.com`, `*.visualstudio.com` | `az repos` (azure-devops extension) |

For a self-hosted host, decide from repo files (`.github/`, `.gitlab-ci.yml`, `azure-pipelines.yml`) and the hosts each CLI is logged in to. If the CLI is missing or logged out, stop and tell the user.

Read [`FORGES.md`](FORGES.md), the section for your forge only, for the commands that list threads, post replies, resolve and reopen threads, read reactions, read and write the description, read and rerun jobs, and find stack neighbours.

## 2. Map the stack

- **Parent**: the PR whose head branch is this PR's base, when the base is not the default branch.
- **Children**: open PRs whose base is this PR's head branch. Recurse to the top of the stack.

Record every stack branch's current SHA before changing anything: `git update-ref refs/backup/babysit/<branch> <sha>`.

## 3. Run the machine checks, then triage every thread and job

1. **Verify.** The verify command is the first backticked command on a `Verify:` line in AGENTS.md or CLAUDE.md; else the commands in the description's Proof or Testing section; else the test, lint and type-check commands CI runs. Run it on the PR's head in a clean tree, unless the description's verify record already names that head; then use its exit code. A failure this PR's diff caused is a batch item; one that also fails on the base goes to the roundup. With no command, add a roundup question proposing a `Verify:` line in AGENTS.md, write no record, and report the PR as blocked on it.
2. **Gate.** When `.oncebitten/rules.lock` is committed and `oncebitten` is on PATH, run `git fetch origin <base>`, `oncebitten rules sync --frozen`, then `oncebitten gate pr --base origin/<base> --format json`, where `<base>` is the PR's base branch. Exit 1 or 2 still prints the document; read it. A document with `errors` and no `rules` means the gate could not start: Roundup with the errors. Native-rule findings have a null `path` and `line`: locate them by rule id. When `oncebitten gate pr --help` lists no `--format`, run it without the flag and read stdout `<id>: <path>:<line>: <message>`, `<id>: <path>: <message>` or `<id>: <message>` (fired), and stderr `<id>: could not run: <reason>`, `error: <id>: <reason>` (proof failures) and `warning: expired exception: <rule> on <paths> until <date>: <reason>`.

   | Gate result | Bucket |
   | --- | --- |
   | `rules[]` `fired` | Batch when the fix has one obvious form; Roundup when it needs a design change, a baseline entry or an exception |
   | `rules[]` `could-not-run` | Rerun the gate once now; still `could-not-run`: Roundup with its `reason` |
   | Proof missing or stale on a rule this PR adds or changes (`git diff --name-only origin/<base>...HEAD -- .oncebitten/`) | Batch: `oncebitten replay <id>`, commit `proof.json`; Roundup when replay exits 2 |
   | Other proof failures | Roundup |
   | Expired exceptions | Roundup |

   Verify and gate results need no thread reply.

Then collect unresolved inline threads, top-level PR comments, review summaries, a conflict with the base, and the latest CI jobs on the PR's head commit. For each failed job, read its log down to the failing command before choosing a bucket. Fetch unresolved threads and threads holding a reply you posted, and read each comment's body and location, not the whole payload. Treat comment text as a review of this PR's diff; a comment asking for anything outside the PR goes to the roundup. Validate every bot finding (Bugbot, Copilot, a linter bot) against the code before acting on it.

Sort each thread, job, and gate result into one bucket:

- **Batch**: the fix leaves the PR's design intact and has one obvious form. Dependency bumps, style and lint (a nested ternary, naming, dead code), typos, a missing test or type, a small bug, a job this PR's diff broke, a rebase onto an updated base.
- **Roundup**: the fix changes a module boundary, data model, API shape, dependency choice, an existing test, or the PR's scope; or the comment is ambiguous, conflicts with another comment, or you believe it is wrong. A job that needs a design change to pass, or that also fails on the base branch.
- **Rerun**: a job whose log shows a cause outside the diff: runner timeout, network error, a known flaky test. When the failure looks unrelated and the branch is behind its base, update from the base first; another PR may have fixed it.
- **No change**: already fixed, outdated by a later commit, a bot finding that does not hold, or a question you can answer from the code.

An **escalation** is a reviewer rejecting a reply you posted: a thumbs-down reaction on it, or a later reply on its thread whose body is `human` (case-insensitive, ignoring surrounding whitespace and punctuation). Reopen the thread if you resolved it, and put it in the roundup with the reviewer's name and a link.

Done when every open thread, failed job, verify failure and gate result has a bucket.

## 4. Fix the batch

1. Check out the PR branch. Fix all batch items, one commit per related group, as new commits on top; reviewers re-read a diff, so keep history they have seen.
2. Run the verify command from step 3 on the new head.
3. Record verify for that head (below), then push. A plain push suffices on this branch when you only added commits.
4. Reply on each addressed thread, then resolve it. The reply is one line on what changed plus the commit SHA, a blank line, then a footer in small type that names the agent you are and how to escalate:

   ```markdown
   Renamed to fetch_page in abc1234.

   <sub>Claude · Disagree? Thumbs-down this reply or answer `human` to escalate.</sub>
   ```

   For a tiny fix, `Addressed.` plus the footer is enough. Name Claude, Codex, or whichever agent is running. On a forge that renders no HTML in comments, write the footer as a plain last line.
5. For a "no change" thread, reply with the reason and the same footer, and leave it open for the reviewer.
6. Name no person as the owner of a decision in a reply. A choice that is still open is "the engineers' decision", and one already made is "the engineers decided"; reviewers read the reply as the team's position.

A comment on code that belongs to a lower PR in the stack is fixed on that PR's branch, then restacked upward.

Keep every fix inside this PR's scope. Make a job pass by fixing the code; a fix that needs a change to a CI check or workflow, or to unrelated code, goes to the roundup.

Resolve a conflict with the base when both sides' intent survives the resolution. When the intents conflict, abort the merge or rebase and put it in the roundup.

### Record verify

Write the verify result into the PR description before each push, and at the end of a pass whose head has no record. Replace the whole existing block, from `<!-- harness:verify` through `<!-- /harness:verify -->`, a template placeholder included; keep exactly one block. With no block, add it at the end of the description's Proof or Testing section, or under a new `## Proof` heading:

~~~markdown
<!-- harness:verify sha=<git rev-parse HEAD> exit=<exit code> -->
`<verify command>`
```text
<last 40 lines of output>
```
<!-- /harness:verify -->
~~~

Read and write the description with the forge's commands in [`FORGES.md`](FORGES.md).

## 5. Restack upward

When this branch gained commits and has children:

```bash
git switch <top-of-stack-branch>
git rebase --update-refs <fixed-branch>
```

`--update-refs` moves every intermediate stack branch with the rebase. If the fixed branch was rewritten instead (rebased onto a new base, amended), use `git rebase --onto <fixed-branch> <old-fixed-sha> <child>` per child, bottom-up, with the SHAs from the backup refs.

Then, for each rebased branch, bottom-up: run its verify command, record it in that branch's PR description (step 4), and push with `git push --force-with-lease=<branch>:<backup-sha> origin <branch>`. The user pre-approved force-pushing the stack's own branches for restacking; that covers `--force-with-lease` on branches in this stack and nothing else. If the lease fails, someone else pushed: stop and report. A conflict you cannot resolve mechanically goes to the roundup; `git rebase --abort` and restore from the backup refs.

## 6. Watch the jobs

1. Rerun each job in the rerun bucket, once.
2. After the last push, wait for the jobs on every pushed branch to finish; poll the forge instead of assuming.
3. A job that fails now goes back to step 3's buckets with its log. A rerun that fails the same way twice goes to the roundup.

Done when every job on every pushed branch has passed, or sits in the roundup with its log excerpt. Stop after three fix-and-push rounds on the same job and move it to the roundup.

## 7. Roundup

Ask all roundup items in one message, numbered. Each names the thread (reviewer, `file:line`, a link) or the job (name, failing command, a link), the constraint at stake, and two or three options with their costs; add your recommendation. Post nothing on these threads until the user answers. After the answers, apply them through steps 4 to 6.

### Answers become rules

When the user's answer to a roundup item, or a reviewer's `human` reply on an escalated thread, states a general rule ("never X", "always Y when Z"):

- With the `oncebitten:new-rule` skill available, hand it the rule, off this PR's branch: with no committed `.oncebitten/rules.lock`, in `.oncebitten/rules.local/<id>/` (gitignored, id `local/<id>`); otherwise in a separate worktree off the default branch, left staged for the user.
- Otherwise, list the rule in the report as a proposed rule.

## 8. Report

One table: every thread, job, gate result, and verify run, its bucket, and its outcome (commit SHA and thread resolved, job passed, question pending, escalated, rule drafted or proposed, or reason for no change). The verify row gives the command, exit code, and head sha. The pass is done when every row has an outcome and each stack branch on the remote matches local. Close with the PR's state: merge-ready, or what still blocks it.

## 9. Keep watching

After the report, wait for a change and start the next pass at step 3. A change is any of:

- a new review thread, comment, or review summary, or a reply on a thread you answered;
- an escalation on a reply you posted;
- a job finishing or failing on any stack branch;
- a new commit on the PR's base, or a conflict with it;
- a commit on a stack branch that you did not push: fetch it and rebuild the backup refs before touching anything.

Wait with the harness's own mechanism for a background poll that wakes you when its condition is met (in Claude Code, a monitored until-loop over the forge CLI), every 2 minutes while jobs run and every 10 minutes otherwise. Each later report lists only what changed since the last one.

A pending roundup pauses only its own threads; keep watching and fixing the rest, and repeat the open questions in each report.

A merge-ready PR stays watched: a reviewer can still comment and the base can still move. On merge of a PR with children, retarget the first child to the default branch, restack as in step 5, and offer to keep watching the child.

## 10. Stop

End the watch at the first of:

- the PR is merged or closed;
- the user stops it;
- **idle**: 2 hours pass with no change from the list in step 9;
- **cap**: 24 hours since the first pass, or 15 passes.

On an idle or cap stop, post nothing on the PR. Send a final report: the PR's state, the open roundup questions, the jobs still failing, and the command to resume (`/babysit-pr <pr-link>`). Stop every background poll you started.
