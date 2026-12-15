# Competitive Intelligence Agent

Use [DISCOVERY.md](DISCOVERY.md) as the approved baseline and [SPEC.md](SPEC.md) as the approved requirements. Obtain human approval for critical or architectural decisions and before merging. Keep draft specifications and tickets local until the maintainer authorizes GitHub publication.

## Issue workflow

Work on one approved, unblocked issue at a time. Read the issue, its comments, the approved specification, and relevant ADRs before planning.

1. Planning hands off the issue link, scope, acceptance criteria, vertical slices, agreed test boundaries, dependencies, and decisions requiring approval.
2. Implementation works on the issue branch. Build small, independently verifiable vertical slices. For each behavior change, start with a failing test at the highest practical public boundary, make it pass with the smallest change, and keep tests passing through any agreed refactoring. Capture failing and passing results and run the applicable checks.
3. Prepare a linked draft PR and hand off the issue, approved specification, diff, test and check results, and known limitations. Independent Review starts in fresh context, checks acceptance criteria, defects, regressions, and test gaps, and reports findings with file references. Review is read-only. Implementation addresses the findings and reruns the relevant checks.

See [running the Codex development roles](docs/agents/development-workflow.md) for the role names, session permissions, and handoff procedure.

## Git workflow

Use one short-lived branch per GitHub Issue, named `<type>/<issue-number>-<short-description>`. Follow the approved Conventional Commits types, scopes, and English subject rules in `DISCOVERY.md` for commit messages and PR titles. Use `<type>(<scope>): <description>` with the Conventional Commits breaking-change form when applicable.

Link each implementation PR to its issue and include a summary, implementation details, testing evidence, acceptance criteria, and known limitations. Require independent review, passing mandatory CI checks, and human approval before squash merging into `main`. Use the PR title and description as the basis for the squash commit. Keep `main` linear, disable auto-merge, and delete feature branches after merging. Block direct pushes, force pushes, and deletion of `main` where GitHub permissions and protection rules allow. Follow the review and merge requirements while repository enforcement is pending.

## Agent skills

Use Codex as the primary coding agent and keep GitHub Copilot instructions complementary to this file. Choose the smallest applicable set from the [versioned skill inventory](docs/agents/skills-upstream.md). Obtain maintainer approval before adding skills and follow repository approval boundaries when invoking them. Write repository documentation and issues in English.

### Issue tracker

Track work in GitHub Issues for `sandroferraz/competitive-intelligence-agent` and manage the backlog in GitHub Projects. See [issue tracker instructions](docs/agents/issue-tracker.md).

### Domain docs

Use the single-context layout with a root glossary and ADRs under `docs/adr/` when available. Flag conflicts with existing ADRs and record new architectural decisions after approval. See [domain documentation instructions](docs/agents/domain.md).
