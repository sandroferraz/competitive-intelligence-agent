# Vendored agent skills

| Item | Value |
| --- | --- |
| Upstream | [mattpocock/skills](https://github.com/mattpocock/skills) |
| Pinned commit | [`bbadaa631c37af594e5a05c9cefacd9956136b18`](https://github.com/mattpocock/skills/tree/bbadaa631c37af594e5a05c9cefacd9956136b18) |
| License | MIT. See the [upstream notice](../../.agents/skills/LICENSE-mattpocock.txt). |
| Copy method | Original planning skills used `skills` CLI 1.9.1 in project copy mode. The additions approved for #15 are complete directories copied directly from the pinned Git tree. |

| Role | Skills and dependencies |
| --- | --- |
| Planning | Use `setup-matt-pocock-skills` as the setup reference, `to-spec` for specification work, and `to-tickets` for ticket breakdown. The planning skills use the local tracker and domain guidance. GitHub publication requires maintainer authorization, authenticated `gh` with repository access, and the existing `ready-for-agent` label. |
| Implementation | Use `tdd` for test-first vertical slices. Consult `codebase-design` when the test boundary or interface is in question. Both include their upstream references and require no additional packages or MCP servers. Confirm test boundaries during planning and use the repository's independent review handoff after implementation. |
| Independent Review | Follow the fresh-context review procedure in [AGENTS.md](../../AGENTS.md). The upstream `code-review` skill is deferred because its nested reviewers would add orchestration to the approved workflow. |

## Client usage

[Codex](https://developers.openai.com/codex/skills) and [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) document discovery under `.agents/skills/`. Invoke the planning skills explicitly, for example with `$to-spec` in Codex or `/to-spec` in Copilot CLI. Use `/skills list` and `/skills info <name>` in Copilot CLI to inspect discovery. Codex can use the bundled `agents/openai.yaml` metadata. For Copilot, rely on `SKILL.md` and its bundled references. If a client cannot resolve a skill call from another skill, explicitly load the named repository-local skill.

The #15 validation used a fresh checkout with the proposed files and isolated client configuration. Codex 0.172.0-alpha.2 and Copilot CLI 1.0.117 each listed all five skills as enabled from the repository directory. Live prompt tests were blocked by Codex session storage permissions with the managed profile and by model authentication with the isolated profile. Copilot prompt authentication also failed. Automatic invocation and nested skill calls remain unverified.

## Updates

A fresh checkout contains the complete skill directories. To update them, review the proposed upstream revision and dependency changes, copy the approved directories from that immutable revision, and compare each copied file with upstream. Record the revision and preserve the upstream MIT notice in the same change. Verify discovery again from a clean checkout.
