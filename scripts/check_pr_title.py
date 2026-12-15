"""Check the mechanically verifiable PR title rules in DISCOVERY.md."""

import argparse
import re
import sys

# Keep these lists in sync with DISCOVERY.md points 92 and 93.
COMMIT_TYPES = (
    "feat", "fix", "docs", "refactor", "test", "perf", "build", "ci",
    "chore", "style", "revert",
)
COMMIT_SCOPES = (
    "domain", "application", "agents", "orchestration", "llm", "mcp",
    "tools", "persistence", "cli", "eval", "security", "observability",
    "config", "skills", "scaffold", "deps", "repo", "spec", "portfolio",
)
TITLE = re.compile(r"([a-z]+)\(([a-z]+)\)!?: [a-z].*")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title")
    title = parser.parse_args().title.rstrip()

    match = TITLE.fullmatch(title)
    if not match:
        print(
            "Use <type>(<scope>): <description>, starting the description "
            "with a lowercase letter. An optional ! follows the scope.",
            file=sys.stderr,
        )
        return 1
    commit_type, scope = match.groups()
    if commit_type not in COMMIT_TYPES:
        print(f"Use an approved type: {', '.join(COMMIT_TYPES)}.", file=sys.stderr)
        return 1
    if scope not in COMMIT_SCOPES:
        print(f"Use an approved scope: {', '.join(COMMIT_SCOPES)}.", file=sys.stderr)
        return 1
    if title.endswith("."):
        print("Remove the period at the end of the PR title.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
