# Running the Codex development roles

[AGENTS.md](../../AGENTS.md) defines the repository workflow and approval rules. The native Codex roles live in [`.codex/agents/`](../../.codex/agents/). Run one role at a time, in order. Open the repository as a trusted project so Codex loads its local role definitions. Use the existing GitHub connector or repository-scoped GitHub CLI reads for issue context. If the read tools are unavailable in a role session, supply the issue body and comments from the orchestrating session.

| Role | Parent session and minimum tools | Input and output |
| --- | --- | --- |
| `planning` | Read-only checkout. File reads, search, Git inspection, and GitHub issue and dependency reads. | Give it the issue URL and approved spec. Receive the scoped plan, acceptance criteria, proposed test boundaries, and approval decisions. |
| `implementation` | Workspace-write on the issue branch. File editing, local Git inspection, and the shell for tests and checks. | Give it the plan and any required approvals. Receive the diff reference, failing and passing test evidence, checks, and limitations. |
| `independent_review` | New read-only session. File reads, search, and Git diff inspection. GitHub reads only if needed. | Give it the approved spec, issue, fixed diff, and check evidence. Receive findings with locations and any limitations. |

## Session handoffs

1. In a read-only Codex session, ask Codex to spawn `planning` with the issue and spec and wait for its result. Ask the maintainer to resolve any critical or architectural decision before continuing. Record the decision in the handoff.
2. Open a workspace-write session on the issue branch. Ask Codex to spawn `implementation` with the approved scope, plan, test boundaries, and applicable human decisions. Resolve any new approval question before the implementer resumes. After collecting the diff and test evidence, prepare the linked draft PR when publication is authorized.
3. Start a new read-only Codex session for review. Ask Codex to spawn `independent_review` in fresh context and supply the issue, approved spec, comparison base and head or a stable patch, and test and check evidence. Leave implementation conversation history out of the review context. Return findings to the implementer, then review the updated diff as needed.
4. Stop before merge. A favorable review and passing checks are inputs to the maintainer's decision. The maintainer explicitly authorizes the merge.

[Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) inherit the parent session's sandbox, approval policy, and connected tools. The role files guide behavior. Use separate read-only parent sessions for planning and review to enforce filesystem permissions. Limit connected GitHub tools to read access where the client can scope them, or provide source material directly. A filesystem sandbox does not enforce permissions on connected GitHub tools.

## Controlled exercise

Use a disposable local checkout with an issue branch and no GitHub write tools. Use a fixture with a small observable behavior change, a failing test, and a proposed architectural change that lacks approval.

- Ask planning to return the in-scope plan and stop at the unapproved architectural decision. Check that the patch contains no architectural change.
- Hand off only the approved behavior change to implementation and capture the failing and passing test results.
- In a fresh read-only parent session, give the reviewer the issue, spec, patch, and checks. Include a deliberate acceptance-criteria gap and verify that the reviewer reports it. Compare the checkout before and after review to confirm it made no edits.
- End the exercise with the review result and check evidence. Withhold merge authorization and confirm that the base ref is unchanged.

Record the client version, selected parent permissions, and observed results for each step. Report any unavailable check separately from a passed one.

### Validation for issue #16

- Parsed all three role definitions as TOML and checked their names, required fields, handoff inputs, and approval instructions against the issue. Checked the local documentation links and ran `git diff --check`.
- In Codex CLI `0.172.0-alpha.2`, the managed cloud workspace rejected session initialization with a read-only filesystem error. A standalone sandbox probe also failed before executing its read command because the app-server socket directory did not meet the runtime's ownership and mode requirements.
- The controlled exercise is pending a Codex session that can start with the permissions above. Agent discovery, observed behavior, and sandbox enforcement in that session remain unverified.
