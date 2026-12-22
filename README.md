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

Offline runs require no API key and incur no provider charges. The CLI
blocks `--live`. See the [M1 cost estimate and safeguards](docs/m1-budget.md)
for the approved limits and offline verification steps.

## Run the fixed live MCP comparison

```sh
uv run --locked cia-mcp-smoke --confirm-live
```

This explicit opt-in sends one fixed public query about Trello and Asana
workflows to Exa. It takes no question, credentials, or other search arguments.
The command writes `report.md` and `report.json` under `artifacts/<execution-id>/`
and uses the same exit codes as the offline command. The report compares cited
vendor statements about task organization. It reports incomplete coverage when
relevant excerpts are missing and does not infer feature parity.

We selected the [MIT-licensed Exa MCP server](https://github.com/exa-labs/exa-mcp-server/blob/main/LICENSE)
for this narrow PoC after one anonymous smoke test retrieved three attributable
sources. These were [Atlassian’s Trello support guide](https://support.atlassian.com/trello/docs/using-trello/),
[Trello’s product guide](https://trello.com/guide/trello-101), and
[Asana’s vendor comparison page](https://asana.com/compare/asana-vs-trello).
That run verified retrieval before the final relevance checks. Vendor material
is useful for attribution and can be promotional or incomplete.

The client permits the fixed HTTPS endpoint and the selected read-only search,
with no redirects or client retries. Its run deadline is 12 seconds, the
cumulative response-body cap is 128 KiB, and the search requests at most three
results with excerpts bounded to 600 characters. It retains the platform proxy
and TLS settings and sends no application credentials to the MCP origin.
Anonymous access can be rate-limited and incurs no credentialed API charges.
[Exa’s server may retry upstream](https://github.com/exa-labs/exa-mcp-server/blob/main/src/tools/webSearchAdvanced.ts).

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
