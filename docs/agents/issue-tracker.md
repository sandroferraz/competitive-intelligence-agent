# Issue tracker: GitHub

Use GitHub Issues in `sandroferraz/competitive-intelligence-agent` for specs approved for publication, implementation tickets, and native blocking relationships. Use the maintainer-designated [GitHub Project](https://github.com/users/sandroferraz/projects/1/views/1) for the backlog. Its owner is `sandroferraz` and its project number is `1`.

Draft specifications in `SPEC.md`. Publish an approved specification or its implementation tickets only after the maintainer authorizes GitHub publication.

The publishing skills use the existing `ready-for-agent` label for approved work. Verify the active GitHub CLI identity and its repository access before an authorized write.

Commitizen and Release Please are outside M0.

## Conventions

- **Create an issue**: `gh issue create --repo sandroferraz/competitive-intelligence-agent --title "..." --body "..."`. Use a heredoc for multi-line bodies.
- **Read an issue**: `gh issue view --repo sandroferraz/competitive-intelligence-agent <number> --json number,title,body,labels,comments`.
- **List issues**: `gh issue list --repo sandroferraz/competitive-intelligence-agent --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` with appropriate `--label` and `--state` filters.
- **Make an issue a sub-issue of a parent**: `gh issue create --repo sandroferraz/competitive-intelligence-agent --parent <parent> ...`, or `gh issue edit --repo sandroferraz/competitive-intelligence-agent <parent> --add-sub-issue <child>` afterwards (`gh` 2.94+). Older `gh`: `gh api --method POST repos/sandroferraz/competitive-intelligence-agent/issues/<parent>/sub_issues -F sub_issue_id=<child-db-id>` (database id, as in **Blocking** below). Without sub-issues, put `Part of #<parent>` at the top of the child body.
- **Blocking**: GitHub's **native issue dependencies**, the canonical, UI-visible representation. Add an edge with `gh issue create --repo sandroferraz/competitive-intelligence-agent --blocked-by <n>,<n> ...` or `gh issue edit --repo sandroferraz/competitive-intelligence-agent <child> --add-blocked-by <blocker>` (`gh` 2.94+). Older `gh`: `gh api --method POST repos/sandroferraz/competitive-intelligence-agent/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, where `<blocker-db-id>` is the blocker's numeric **database id** (`gh api repos/sandroferraz/competitive-intelligence-agent/issues/<n> --jq .id`, _not_ the `#number` or `node_id`). Where dependencies aren't available, fall back to a `Blocked by: #<n>, #<n>` line at the top of the child body. A ticket is unblocked when every blocker is closed.
- **Count open blockers**: `gh api repos/sandroferraz/competitive-intelligence-agent/issues/<n> --jq .issue_dependencies_summary.blocked_by` (open blockers only; 0 means startable). `gh issue view --repo sandroferraz/competitive-intelligence-agent <n> --json blockedBy` also lists closed blockers, so filter it: `--jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'`.
- **Comment on an issue**: `gh issue comment --repo sandroferraz/competitive-intelligence-agent <number> --body "..."`
- **Apply / remove labels**: `gh issue edit --repo sandroferraz/competitive-intelligence-agent <number> --add-label "..."` / `--remove-label "..."`
- **Close**: post the explanation with `gh issue comment --repo sandroferraz/competitive-intelligence-agent <number> --body "..."`, then `gh issue close --repo sandroferraz/competitive-intelligence-agent <number>`. On an already-closed issue, `gh issue close --repo sandroferraz/competitive-intelligence-agent --comment` drops the comment and still exits 0.

## Repository targeting

Scope every issue and pull-request command explicitly with `--repo sandroferraz/competitive-intelligence-agent`. For GitHub API or connector calls, use the same explicit owner and repository. Scope repository API routes to `repos/sandroferraz/competitive-intelligence-agent/`. Interpret bare issue numbers and resolve blockers in this repository.

Before the first write in each session, run `gh repo view sandroferraz/competitive-intelligence-agent --json nameWithOwner --jq .nameWithOwner`, or verify the repository with the GitHub connector. Proceed only if the result is `sandroferraz/competitive-intelligence-agent` and publication has been authorized. For authorized Project operations, target owner `sandroferraz` and Project `1` explicitly, and verify that any issue or pull request being added belongs to this repository. Treat `mattpocock/skills` as the upstream source for the installed skills.

## Pull requests as a triage surface

**PRs as a request surface: no.** _(Set to `yes` if this repo treats external PRs as feature requests; `/triage` reads this flag.)_

When set to `yes`, PRs run through the same labels and states as issues, using the `gh pr` equivalents:

- **Read a PR**: `gh pr view --repo sandroferraz/competitive-intelligence-agent <number>`, then `gh pr view --repo sandroferraz/competitive-intelligence-agent <number> --comments` (off a TTY, `--comments` prints only the comments, not the body), and `gh pr diff --repo sandroferraz/competitive-intelligence-agent <number>` for the diff.
- **List external PRs for triage**: `gh api --paginate 'repos/sandroferraz/competitive-intelligence-agent/pulls?state=open' --jq '.[] | select(.author_association | IN("OWNER","MEMBER","COLLABORATOR") | not) | {number, title, author: .user.login, author_association, labels: [.labels[].name]}'`.
- **Comment / label / close**: `gh pr comment --repo sandroferraz/competitive-intelligence-agent`, `gh pr edit --repo sandroferraz/competitive-intelligence-agent --add-label`/`--remove-label`, `gh pr close --repo sandroferraz/competitive-intelligence-agent`.

GitHub shares one number space across issues and PRs, so a bare `#42` may be either: resolve with `gh pr view --repo sandroferraz/competitive-intelligence-agent 42` and fall back to `gh issue view --repo sandroferraz/competitive-intelligence-agent 42`.

## When a skill says "publish to the issue tracker"

Create a GitHub issue in the configured repository after the maintainer authorizes publication.

## When a skill says "fetch the relevant ticket"

Read it as in **Read an issue** above.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a single issue with **child** issues as tickets.

- **Map**: a single issue labelled `wayfinder:map`, holding the Notes / Decisions-so-far / Fog body. `gh issue create --repo sandroferraz/competitive-intelligence-agent --label wayfinder:map`.
- **Child ticket**: an issue linked to the map as a GitHub sub-issue (see **Make an issue a sub-issue of a parent**). Where sub-issues aren't enabled, add the child to a task list in the map body and put `Part of #<map>` at the top of the child body. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`). Once claimed, the ticket is assigned to the driving dev.
- **Blocking**: see **Blocking** under Conventions.
- **Frontier query**: list the map's open children (`gh issue list --repo sandroferraz/competitive-intelligence-agent --state open`, scoped to the map's sub-issues / task list), drop any with an open blocker (see **Count open blockers**, or an open issue in the `Blocked by` line) or an assignee; first in map order wins.
- **Claim**: `gh issue edit --repo sandroferraz/competitive-intelligence-agent <n> --add-assignee @me`, the session's first write.
- **Resolve**: `gh issue comment --repo sandroferraz/competitive-intelligence-agent <n> --body "<answer>"`, then `gh issue close --repo sandroferraz/competitive-intelligence-agent <n>`, then append a context pointer (gist + link) to the map's Decisions-so-far.
