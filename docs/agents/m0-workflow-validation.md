# M0 workflow validation

[Issue #17](https://github.com/sandroferraz/competitive-intelligence-agent/issues/17) follows the [approved specification](https://github.com/sandroferraz/competitive-intelligence-agent/blob/a68a9fa847882005dfa8ddd8943e8766c65e4a0b/SPEC.md) and the [development workflow](development-workflow.md). Both native blockers, #3 and #16, are closed. The maintainer approved the validation plan and its documentation-only scope.

## Workflow evidence

| Step | Evidence and remaining work |
| --- | --- |
| Planning and issue branch | The #17 planning handoff defined scope, dependencies, checks, and approval gates. The planning subagent received the project role instructions directly while the checkout was unavailable. The validation record was prepared on `chore/17-workflow-validation` from `8d732f2918eec2c46934cb2dc57bf9c87754ed0c`. The current run demonstrates local workspace writes. Automatic project-role loading and the effective role-specific approval policies remain unverified for this run. |
| Skills, TDD, and architecture gate | [PR #18](https://github.com/sandroferraz/competitive-intelligence-agent/pull/18) recorded supported skill discovery and tracker setup. [PR #19](https://github.com/sandroferraz/competitive-intelligence-agent/pull/19) recorded the named-greeting CLI test failing and then passing, Planning pausing at an unapproved architecture proposal, and a fresh reviewer finding a deliberate gap with the checkout and base unchanged. A separate probe verified the Implementation permissions without a model call. The model-driven implementation's effective profile was unavailable. |
| Draft PR and CI | [PR #20](https://github.com/sandroferraz/competitive-intelligence-agent/pull/20) used the issue branch `ci/3-contributor-checks` and linked #3. Its [timeline](https://api.github.com/repos/sandroferraz/competitive-intelligence-agent/issues/20/timeline) records the maintainer marking it ready for review after the draft stage. Its [opening run](https://github.com/sandroferraz/competitive-intelligence-agent/actions/runs/49678482413) failed PR title validation while Ruff, mypy, and pytest passed. Its [next run](https://github.com/sandroferraz/competitive-intelligence-agent/actions/runs/49678558030) passed all four jobs. The linked #17 draft PR requires publication authorization. Capture the four jobs at the reviewed #17 head and retain a fresh independent review of the fixed diff. |
| Human approval and squash | The [#19 timeline](https://api.github.com/repos/sandroferraz/competitive-intelligence-agent/issues/19/timeline) records the maintainer merging the PR and a subsequent `head_ref_deleted` event attributed to the maintainer. This records branch cleanup for that PR. The current automatic branch deletion setting is disabled. The [resulting commit](https://github.com/sandroferraz/competitive-intelligence-agent/commit/9a88691ab876e0d15130be9fc590d54d5357d9ce) has one parent, `65cdbde`, and replaces the three PR commits. The #19 and #20 formal review lists were empty. Explicit pre-merge approval remains unverified in those records. Record the #17 review, check outcomes and maintainer decision before any authorized squash. Record the squash and branch cleanup in an authorized run, or record the sandbox result or unchanged base at the stop-before-merge gate. |

The #17 documentation check verifies the required sections and GitHub source references. It failed before implementation because the record was absent and passed after the record was added. The historical CLI behavior test supplies the TDD evidence.

Local checks passed on Python 3.12.14 with the locked dependencies. Ruff passed, mypy found no issues, all 11 pytest cases passed, and the proposed title `docs(agents): record M0 workflow validation` passed validation.

A Codex CLI `0.172.0-alpha.2` read-only session probe first hit a read-only filesystem error during startup. The subsequent probe printed `sandbox: read-only` and `approval: never`, warned about project trust, and received HTTP 401 on its model request. The probe established the reported permissions. A native project-role review remains pending.

## Repository enforcement

The GitHub API read for #17 reported the following settings. The detailed branch-protection endpoint returned HTTP 403 to the connector. A maintainer can confirm the effective rules using repository settings.

| Approved requirement | Observed state |
| --- | --- |
| Squash-only merge | Squash, merge commits, and rebase are enabled. |
| Auto-merge disabled | Disabled. |
| Automatic feature-branch cleanup | Disabled. |
| Pull requests, human approval, and required checks on `main` | `main` reports `protected: false` with no required check contexts. Approval enforcement was unavailable through the detailed endpoint. The workflow publishes `Ruff`, `mypy`, `pytest`, and `PR title`. |
| Linear history and blocks on direct pushes, force pushes, and deletion of `main` | The known `secure-branch` ruleset is disabled and contains deletion and non-fast-forward rules. Confirm the effective restrictions with a maintainer. |

Obtain separate approval for settings changes. If GitHub cannot enforce the approved controls, record which controls require a manual gate and obtain explicit maintainer approval for that gate before closing M0. The proposed manual gate requires a linked PR, fresh independent review, passing checks at the reviewed head, explicit maintainer approval, maintainer-operated squash and branch cleanup, and a record of each outcome. Where branch restrictions require a manual fallback, the gate prohibits direct pushes, force pushes, and deletion of `main`.

## Backlog dependencies

The native dependency reads were available. Seven of the 17 declared edges match GitHub's native links, and ten remain recorded in issue bodies. The lists below identify the issue and its blockers. Source records are in the [issue backlog](https://github.com/sandroferraz/competitive-intelligence-agent/issues?q=is%3Aissue) and the fallback is documented in the [tracker guidance](issue-tracker.md).

| Representation | Issues and blockers |
| --- | --- |
| Native links verified | #4 (#3, #17), #9 (#8), #12 (#9), #16 (#15), #17 (#3, #16) |
| Issue-body fallback | #5 (#4), #6 (#5), #7 (#6), #8 (#6), #10 (#6), #11 (#9, #10), #13 (#11, #12), #14 (#13) |

The issue bodies preserve the declared blockers while native links are incomplete. Native write access was outside this audit. Reconcile any backlog discrepancy with the maintainer and obtain authorization before repairing links.

## M0 retrospective

Ticket elapsed time uses public GitHub issue creation and closure timestamps in UTC. It includes waiting time. Active effort, intervention totals, approval rates, regression totals, and model costs are unavailable unless captured with the ticket. Review findings below describe the evidence available for each ticket.

| Ticket | Ticket elapsed time | Observed human interventions | Review findings | First-pass approval | Regressions | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| [#15](https://github.com/sandroferraz/competitive-intelligence-agent/issues/15) | 20 h 37 min | Maintainer confirmed the backlog Project. Total unavailable. | Unavailable. | Unavailable. | Unavailable. | Unavailable. |
| [#16](https://github.com/sandroferraz/competitive-intelligence-agent/issues/16) | 16 d 22 h 1 min | Maintainer reported running the three roles in separate sessions. Total unavailable. | Review identified approval-policy wording and a stale exercise record. The controlled exercise found the seeded missing-name gap. | The reported independent review required a follow-up. Formal human approval unavailable. | Unavailable. | Unavailable. |
| [#3](https://github.com/sandroferraz/competitive-intelligence-agent/issues/3) | 17 d 22 h 8 min | Maintainer corrected the deliberately invalid PR title and merged. Total unavailable. | Independent review record unavailable. | Unavailable. | Unavailable. | Unavailable. |
| [#17](https://github.com/sandroferraz/competitive-intelligence-agent/issues/17) | Open | Maintainer approved the scope and artifact check. | Pending. | Pending. | Unavailable. | Unavailable. |

The controlled exercise exposed two concrete evidence gaps for future tickets. Save the effective role permissions with each handoff, and retain the independent review and explicit maintainer decision alongside the CI links. Record active effort separately when measured. At each milestone, repeat this table with the measurement source, observed counts, resolution of review findings, and costs where measurable. Keep secrets and raw private conversations out of portfolio evidence.
