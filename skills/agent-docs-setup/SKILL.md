---
name: agent-docs-setup
description: Give a repository the files every coding agent reads before it works and before it opens a PR — an AGENTS.md capped at 20 lines by a hook, a PR or MR template that asks for proof, and an ADR template with statuses and supersession — copied from shipped templates and filled from the repo's own CI. Use when asked to add or refresh AGENTS.md, a PR or MR template, or an ADR template, in a new or existing repo on GitHub, GitLab, or Azure DevOps, or when called from a project-setup skill (uv-setup, rust-setup). Not for writing a single ADR (copy the template) or a PR description (land-change).
---

# Agent docs setup

Copy the files under [`templates/`](templates/), then fill every `{{slot}}` from facts in the repo. Do not retype the templates or improvise sections.

## Gather first

- **Forge**, from `git remote get-url origin`: `github.com` → GitHub; `gitlab` → GitLab; `dev.azure.com` or `visualstudio.com` → Azure DevOps. Ask when the remote does not say.
- **Default branch**: `git symbolic-ref refs/remotes/origin/HEAD`.
- **CI file and its commands**: `.github/workflows/*.yml`, `.gitlab-ci.yml`, or `azure-pipelines.yml`. Copy the commands CI runs, as a developer types them locally; invent none.
- **Hook runner**: `.pre-commit-config.yaml` read by pre-commit or prek. None: stand one up with the pre-commit-setup skill first.
- **What exists**: a current AGENTS.md, CLAUDE.md, PR template, `docs/adr/`, `.oncebitten/rules/`. Keep facts they hold; their structure gives way to the templates.

## Files

| Template | Destination |
|---|---|
| `AGENTS.md` | `AGENTS.md` |
| `pull_request_template.md` | GitHub `.github/pull_request_template.md`; Azure DevOps `.azuredevops/pull_request_template.md`; GitLab `.gitlab/merge_request_templates/Default.md` |
| `adr/template.md`, `adr/README.md` | `docs/adr/` |
| `scripts/check_agents_md_length.py` | `scripts/check_agents_md_length.py` |
| `agents-md.repos.yaml` | appended under `repos:` in `.pre-commit-config.yaml` |

Also add `AGENTS.local.md` to `.gitignore`.

## Fill the slots

- **AGENTS.md**: one line saying what the repo is; one bullet per CI command (`{{validate_command}}`); the CI file, default branch and PR template path. Hard rules: one bullet per rule in `.oncebitten/rules/`, with its id; no rules, delete the section. A calling skill may pass extra one-line rules; they go under Docs and pull requests.
- **PR template**: the CI commands under Testing; one checklist box per CI job; keep the UI box only for a repo with a UI.
- **ADR README**: list existing records in the index.
- Resolve every `<!-- KEEP … -->` and `<!-- DELETE … -->` marker. `grep -rF '{{'` over the copied files must hit nothing.

## Rules

- AGENTS.md stays at 20 lines or fewer. Detail goes in `README.md` or `docs/`, linked from it.
- No CLAUDE.md that imports AGENTS.md: Claude Code reads AGENTS.md itself. Fold an existing shim's facts into AGENTS.md or `docs/`, then delete it.
- The PR template asks for real command output, never claims about it.

## Verify

```bash
pre-commit run --all-files   # or prek; agents-md-length passes
grep -rF '{{' AGENTS.md docs/adr .github .gitlab .azuredevops 2>/dev/null   # expect nothing
```

## Next

land-change, to commit the files and open the PR.
