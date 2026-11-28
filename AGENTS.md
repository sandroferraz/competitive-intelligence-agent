# Competitive Intelligence Agent

Treat `DISCOVERY.md` as the approved baseline. Obtain human approval for critical or architectural decisions and before merging. Keep draft specifications and tickets local until the maintainer authorizes GitHub publication.

## Git workflow

Use one short-lived branch per GitHub Issue, named `<type>/<issue-number>-<short-description>`. Follow the approved Conventional Commits types, scopes, and English subject rules in `DISCOVERY.md` for commit messages and PR titles. Use `<type>(<scope>): <description>` with the Conventional Commits breaking-change form when applicable.

Link each implementation PR to its issue and include a summary, implementation details, testing evidence, acceptance criteria, and known limitations. Require independent review, passing mandatory CI checks, and human approval before squash merging into `main`. Use the PR title and description as the basis for the squash commit. Keep `main` linear, disable auto-merge, and delete feature branches after merging. Block direct pushes, force pushes, and deletion of `main` where GitHub permissions and protection rules allow. Follow the review and merge requirements while repository enforcement is pending.

## Agent skills

Use Codex as the primary coding agent and keep GitHub Copilot instructions complementary to this file. Use the versioned copies under `.agents/skills/` and write repository documentation and issues in English.

### Issue tracker

Track work in GitHub Issues for `sandroferraz/competitive-intelligence-agent` and manage the backlog in GitHub Projects. See [issue tracker instructions](docs/agents/issue-tracker.md).

### Domain docs

Use the single-context layout with a root glossary and ADRs under `docs/adr/` when available. See [domain documentation instructions](docs/agents/domain.md).
