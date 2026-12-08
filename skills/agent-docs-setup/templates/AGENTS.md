# Agent guide

{{one_line_description}}

## Validate your change as CI does (`{{ci_file}}`)

- {{validate_command}}

## Docs and pull requests

- `README.md`: setup, run, configuration. `docs/adr/`: decisions; new ones from `docs/adr/template.md`.
- Branch off `{{default_branch}}`; code reaches it only through a reviewed PR with green CI. One change per PR.
- Fill every section of `{{pr_template_path}}`, also when opening the PR through the API.
- Keep this file to 20 lines (hook `agents-md-length`). Personal notes go in `AGENTS.local.md`, which git ignores.
<!-- KEEP only if .oncebitten/rules/ holds rules; else DELETE from here to the end. -->

## Hard rules (oncebitten enforces them: `.oncebitten/rules/`)

- {{rule}} (`{{rule_id}}`)
