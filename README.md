# competitive-intelligence-agent
Multi-agent competitive intelligence system with evidence-based research, evaluation and AI-native development.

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
