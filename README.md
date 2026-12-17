# competitive-intelligence-agent
Multi-agent competitive intelligence system with evidence-based research, evaluation and AI-native development.

## Run an offline comparison

With uv and Python 3.12, run the following from the repository root.

```sh
uv sync --locked
uv run --locked cia "Compare Trello and Asana" \
  --competitor Trello --competitor Asana \
  --region US --language en --depth basic
```

Only the question is required. Repeat `--competitor` for each product.
Language defaults to `en` and depth accepts `basic` (default) or `detailed`.
The offline model uses English fixtures for Trello, Asana and ClickUp.
Region, language and depth are recorded in the request. The fixtures
provide no localization, regional research or live product data.
Use at least two distinct supported products. Free text matches known names
only and may skip additional unknown products. Pass every name with
`--competitor` to make missing coverage explicit.

Open `report.md` and `report.json` in the printed
`artifacts/<execution-id>/` directory. The JSON includes the request,
so keep secrets out of CLI inputs. Exit codes are 0 for completion, 1 for
failure, 2 for invalid input and 3 for incomplete research.

Offline runs require no API key and incur no provider charges. Live execution
is disabled pending model selection, current pricing and approved limits.
Before a manual smoke test, check the maximum estimated cost including retries
against the remaining USD 15 project budget. Unknown pricing or insufficient
funds must block the test.

## Contributor checks

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run
these commands from the repository root. uv uses the pinned Python 3.12
version and installs the development tools from the committed lockfile.

```sh
uv sync --locked
uv run --locked ruff check .
uv run --locked mypy scripts tests
uv run --locked pytest
```

Check a proposed PR title locally with the same validator used in CI.

```sh
uv run --no-project --python 3.12 python scripts/check_pr_title.py -- 'ci(repo): add contributor checks'
```

See [DISCOVERY.md](DISCOVERY.md) for the approved title types, scopes, and
wording conventions, and [AGENTS.md](AGENTS.md) for the PR workflow.
