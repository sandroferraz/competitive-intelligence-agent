# Competitive Intelligence Agent — Discovery Baseline

Status: approved discovery; specification and tickets pending.
Date: 2026-11-27
Repository: https://github.com/sandroferraz/competitive-intelligence-agent

## Approved decisions (Q1–Q85)

### Product strategy
1. Build a portfolio project to demonstrate competencies and acquire future freelance clients; no existing end customer.
2. Focus on competitive intelligence for businesses.
3. Compare single-agent and multi-agent approaches rather than assuming multi-agent superiority.
4. Target a small functional prototype in 20 hours (revised delivery plan in Q77).
5. Enable reuse in future freelance projects without premature framework extraction.
6. Treat AI-native development methodology as a second portfolio objective.

### Functional requirements
7. Support companies, products and markets across industries.
8. Accept natural-language questions plus optional structured parameters (competitors, region, language, depth).
9. Use public web sources only in v1.0.
10. Produce Markdown reports and structured JSON.
11. Link material factual claims to evidence; record URL, title, retrieval date and relevant excerpt; flag unsupported claims.
12. Make human approval optional and configurable.
13. Start with a CLI; defer web API and frontend.
14. Enforce configurable execution budgets, duration, source/tool counts and review attempts.

### Agents and orchestration
15. Use LangGraph from the start; keep agent business logic independent of it.
16. Two runtime agents: Research & Analysis and Reviewer; no additional agent unless evaluations justify it.
17. Defer LLM-based Supervisor Agent to a later release; deterministic routing initially.
18. Allow autonomous tool selection within explicit permissions and budgets; Reviewer may independently inspect sources.
19. Communicate exclusively through shared workflow state and structured contracts.
20. Configure the same or different models independently for each agent.
21. Workflow decides approval using Reviewer feedback and deterministic checks.
22. Default maximum two correction cycles after initial review, configurable; explicitly incomplete output on exhaustion.
23. Compare architectures with the same tasks, tools, reference models and comparable budgets.
24. No cross-investigation agent memory; checkpoints may persist current-run state.

### Providers and tools
25. Use a minimal own LLM interface implemented via LiteLLM SDK, not a hosted gateway.
26. Only OpenAI integration required initially; other providers remain future work.
27. Configure models independently per agent in YAML.
28. Use official MCP Python SDK.
29. Hybrid native Python tools and external MCP tools.
30. Use external web search independent of the LLM provider.
31. No automatic provider fallback in v1.0.
32. Central Tool Registry with per-agent permissions.

### Evaluation, reliability and security
33. Build evaluation harness in Python and Pytest.
34. Five evaluation scenarios with requirements, reference evidence and rubrics.
35. Use frozen source fixtures and live search; report these separately.
36. Combine deterministic checks, independent LLM Judge and human sample validation.
37. Three runs per scenario and architecture (30 primary benchmark runs); exploratory, not statistically conclusive.
38. Mandatory quality gates for structural/safety requirements; comparative semantic scores until calibrated.
39. Deterministic checks on every PR; real API evaluations triggered manually.
40. Structured logging initially; defer Langfuse.
41. Prompt injection protections and dedicated tests from MVP; treat external data as untrusted.
42. Explicit server allowlist, per-agent tool permissions and read-only external operations; no arbitrary shell/code tools in runtime.
43. Timeouts, bounded transient retries, token/tool/call/duration budgets, estimated cost accounting and explicit failures; stop initiating calls when budgets exhausted.
44. Evaluation output Markdown and JSON including configuration, version, per-run results, quality, cost and duration.

### Software architecture and infrastructure
45. Full Clean Architecture, dependencies pointing inward; create modules incrementally via vertical slices.
46. Single repository for application, evaluations, tests, configurations and documentation.
47. Python 3.12.
48. uv, pyproject.toml and committed uv.lock.
49. Ruff lint/format and mypy.
50. Typer CLI.
51. Version prompts in Markdown files.
52. SQLite workflow checkpoints from the start of the multi-agent workflow; durable pause/resume, distinct from cross-run memory.
53. Persist result artifacts locally as JSON and Markdown by execution ID; exclude raw/sensitive artifacts from Git.
54. YAML, Pydantic Settings and environment variables for secrets.
55. Docker deferred.
56. Separate GitHub Actions CI and manual evaluation workflows.
57. Local execution initially; cloud later.
58. README, Mermaid diagrams, ADRs and case studies.
59. Public repository under MIT license; check third-party licenses and exclude private data/IP.

### AI-native software development
60. Codex primary coding tool, maintain GitHub Copilot compatibility.
61. Three development agents: Planning, Implementation, Review; TDD by implementer and CI checks, no dedicated Testing/Release agent.
62. Native coding-agent orchestration and skills; no custom development LangGraph.
63. Semi-autonomous ticket execution; human approval for critical/architectural decisions and merge.
64. Select relevant Matt Pocock skills and required dependencies, not the entire collection by default.
65. Version reviewed skills in repository, record upstream revision/license and control updates.
66. Introduce own domain-specific skills only as recurring needs arise.
67. AGENTS.md central instructions plus complementary Copilot instructions without duplication.
68. GitHub Issues and Projects for backlog and dependencies.
69. Vertical slices and TDD, not layer-by-layer upfront implementation.
70. Sequential development first; parallel independent tickets/worktrees later.
71. Review agent uses independent context, approved specification and diff.
72. Feature branch per ticket, linked PR, checks, human-approved squash merge.
73. Retrospective per milestone; improve instructions, skills and tests.
74. Public case studies with development metrics and evidence; no raw private conversations or secrets.

### Delivery and portfolio
75. Working name competitive-intelligence-agent; branding deferred until v1.0. Proposed package competitive_intelligence, CLI cia.
76. v0.1 functional prototype, v1.0 portfolio edition, v2.0 advanced edition.
77. Target 20 hours for v0.1 and 50 cumulative hours for v1.0 (planning estimates, not guarantees).
78. Follow M0–M7 roadmap below.
79. Initial API budget USD 15; validate feasibility through smoke tests before benchmarks.
80. Select an existing web search MCP server after proof of concept; no own server initially.
81. English code, prompts, documentation, issues and case studies; reports in requested language.
82. Public development from day one, subject to security and license checks.
83. README, real benchmarks and short demo video; no hosted app required.
84. Freeze v1.0 feature scope; only necessary security, correctness and delivery changes.
85. Specification, tickets, human approval, then implementation. Repository creation and minimal skill setup precede specification; full scaffolding follows approval.

## Functional flow

CLI -> validated ResearchRequest -> initialize workflow state -> Research & Analysis Agent -> Reviewer Agent -> Quality Gate. On failed quality gate, return structured feedback to research agent while correction budget remains; otherwise emit explicitly incomplete outcome. On success, optionally interrupt for human approval; resume using SQLite checkpoint. Human rejection must not publish an approved report. Deterministic report generation produces Markdown and JSON. Single-agent baseline exposes the same public request/result contract, tools, comparable execution limits and mandatory structural/safety checks.

Use cases include comparing Trello, Asana and ClickUp by features, prices, target audiences, advantages and limitations. Reports include executive summary, comparisons, conclusions, cited evidence, uncertainty/limitations, execution status and metrics. Distinguish evidence from inference and explicitly unknown facts.

## Architecture constraints

Domain: entities, value objects and business rules. Application: use cases, agent logic, ports, quality policies, baseline. Infrastructure: LangGraph, LiteLLM, MCP, registry, SQLite, logging and external adapters. Presentation: Typer CLI and Markdown/JSON reporters. Composition root wires concrete adapters. Use Pydantic for structured contracts. Do not expose provider-specific objects through core ports. Tool permissions and execution limits enforced in code, not prompts alone. Record source provenance. Isolate evaluation harness from runtime Reviewer. Avoid empty modules or speculative abstractions.

## Roadmap

| Milestone | Target hours | Deliverable |
|---|---:|---|
| M0 | 3 | Specification/backlog, minimal/full AI scaffolding, CI initial |
| M1 | 5 | First vertical slice: CLI, contracts, OpenAI/LiteLLM, single agent, simulated tools/tests |
| M2 | 4 | MCP PoC and live search, evidence, tool registry, permissions |
| M3 | 8 | Two-agent LangGraph workflow, SQLite, quality gates, correction cycles; v0.1 |
| M4 | 8 | Durable resume, optional approval, reliability, security and failure tests |
| M5 | 12 | Harness, five scenarios, fixtures, Judge, metrics, 30 primary benchmark runs |
| M6 | 5 | Integration/E2E tests, observability, engineering review and CI |
| M7 | 5 | README, ADRs, diagrams, two case studies, video and v1.0 release |

Basic security, secrets protection, read-only permissions and execution limits must precede real external calls; M4 completes hardening. Do not run an unsafe prototype publicly.

v2.0 candidates: Claude/Gemini integration and contract tests, Supervisor Agent, parallelism, Langfuse, Docker, FastAPI and cloud deployment. No fallback or cross-run semantic memory required in v1.0.

## Evaluation and definition of done

Measure factual correctness against evidence, requirement coverage, grounding, relevance, completion rate, schema validity, tool errors, revisions, latency, LLM calls, tokens and estimated cost. Store config, model IDs, prompt/version identifiers, code revision and fixture provenance. Separate reproducible fixture evaluations from live checks. Judge must be distinct from runtime Reviewer; validate a human sample. Do not optimize the dataset solely for multi-agent success. Report failures and uncertainty honestly.

v1.0 acceptance: documented reproducible quickstart; both modes; valid Markdown/JSON with evidence; actual MCP integration; SQLite pause/resume; optional human approval; enforced permissions/budgets and security tests; separate CI/eval workflows; completed five-case benchmark and human sample; public README, ADRs, diagrams, video and both case studies (reliable multi-agent systems; AI-native software development). Document trade-offs, including negative benchmark results.

## Development workflow

Human-approved spec -> ticket -> Planning Agent -> approval for critical changes -> Implementation Agent on branch with TDD -> draft PR -> independent Review Agent and CI -> human approval and squash merge -> milestone retrospective. Track time/ticket, interventions, review findings, first-pass approvals, regressions and costs where measurable.

Potential upstream skills to verify at setup: setup-matt-pocock-skills, grill-me, grill-with-docs, to-spec, to-tickets, implement, tdd, code-review, pr, diagnosing-bugs, improve-codebase-architecture, retro, handoff, implement-spec (future parallelism). Upstream https://github.com/mattpocock/skills. Exact names, paths, licenses, dependencies and Codex/Copilot discovery must be verified against a pinned revision before installation. Keep one canonical source of skill content where feasible. Do not treat these names as verified installed skills.

## Open implementation decisions

- Select real MCP search/fetch server after PoC: license, source retrieval, safety, quality and cost.
- Select OpenAI model IDs and confirm supported structured output/tool calling; model/provider abstraction does not prove cross-provider compatibility.
- Choose five evaluation scenarios, reference fixtures, scoring rubrics and human review sample; calibrate semantic thresholds before enforcing them.
- Define numeric execution budgets, accounting, timeout/retry policy and checkpoint semantics, including safe resume and no duplicated tool calls where feasible. Cost estimates cannot guarantee a strict provider invoice cap.
- Specify precise CLI arguments, schema fields, failure statuses, exit codes and output layout.
- Confirm dependencies and versions, skill discovery and GitHub permissions.
- Validate 20/50-hour estimates and USD 15 budget before spending; report trade-offs rather than silently expanding scope.

These are implementation decisions, not permission to change approved product scope. Flag conflicts and seek human approval for material changes. No code implementation or tickets have been approved yet.

## Git Strategy and Commit Conventions

### Git strategy

86. Use `main` as the main branch and maintain a linear commit history on it.
87. Create one short-lived feature branch per GitHub Issue. Name it `<type>/<issue-number>-<short-description>`.
88. Require a pull request and human approval before merging. Use GitHub's Squash and Merge method.
89. Disable automatic merging and automatically delete feature branches after merging.
90. Prevent direct pushes, force pushes and deletion of `main`, subject to repository permissions and available GitHub protection rules.

### Commit message convention

91. Adopt [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/). Require the subject format `<type>(<scope>): <description>`. A body and footer are optional.
92. Use one of the following commit types.

    | Type | Purpose |
    |---|---|
    | `feat` | New functionality |
    | `fix` | Bug fixes |
    | `docs` | Documentation changes |
    | `refactor` | Code restructuring without behavioral changes |
    | `test` | Test additions or modifications |
    | `perf` | Performance improvements |
    | `build` | Build system and dependency changes |
    | `ci` | Continuous integration changes |
    | `chore` | Maintenance tasks |
    | `style` | Formatting changes without behavioral impact |
    | `revert` | Revert previous changes |

93. Require a valid type and scope. The initial scopes are `domain`, `application`, `agents`, `orchestration`, `llm`, `mcp`, `tools`, `persistence`, `cli`, `eval`, `security`, `observability`, `config`, `skills`, `scaffold`, `deps`, `repo`, `spec` and `portfolio`.
94. Write all commit messages in English. Start the description with a lowercase imperative verb, omit the trailing period and aim for a subject of at most 72 characters.
95. Use the body to explain why the change was necessary when additional context is useful. Reference the associated GitHub Issue when applicable.
96. Explicitly identify breaking changes according to Conventional Commits, using `!` after the scope or a `BREAKING CHANGE:` footer. Exclude secrets and sensitive information from commit messages.

```text
docs(spec): define functional and technical requirements
chore(scaffold): configure development agents
feat(mcp): integrate web search tools
fix(security): prevent unauthorized tool execution
test(eval): add competitive analysis scenarios
ci(repo): add automated quality checks
```

### Pull request conventions

97. Use the same Conventional Commits format for PR titles. Each implementation PR must reference its associated GitHub Issue.
98. Include a summary, implementation details, testing evidence, acceptance criteria and known limitations in each PR description.
99. Use the PR title and description as the basis for the final squash commit message.
100. Require successful mandatory CI checks before merging and independent review before human approval.

### Versioning

101. Adopt [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
102. Follow an explicit release strategy during initial `0.x` development. Define the release criteria and version increments in the specification, preserving the `v0.1` prototype and `v1.0` portfolio milestones in Q76 and the roadmap.
103. After `v1.0`, use Conventional Commits to support semantic version increments.
104. Defer automated release management and changelog generation until a later milestone.

### Enforcement

105. Include Git and commit conventions in `AGENTS.md` and ensure GitHub Copilot instructions stay consistent with it, following Q67.
106. Include a standardized pull request template in the scaffolding backlog.
107. Include a GitHub Actions workflow to validate PR titles in the scaffolding backlog.
108. Consider Commitizen and Release Please for a later milestone. Keep both outside the MVP dependency list.

Carry Q105–Q108 into the future specification and scaffolding backlog.
