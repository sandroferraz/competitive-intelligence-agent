# Competitive Intelligence Agent — Specification

**Status** — Draft for human approval

**Approved baseline** — [DISCOVERY.md](DISCOVERY.md), Q1–Q108

**Delivery targets** — v0.1 functional prototype, v1.0 portfolio edition

## Problem Statement

Competitive research requires collecting information from multiple public sources, distinguishing evidence from inference, and explaining what remains uncertain. A useful report lets a reader verify material claims and recognize when the investigation could not reach a supported conclusion.

This portfolio project also asks an engineering question. Given the same research tasks and comparable resources, how do a single-agent implementation and a two-agent implementation compare in quality, reliability, cost, and latency? A reproducible benchmark and documented development workflow will let readers assess both the results and how the software was built. The project will support future freelance work and reuse through small, focused interfaces. There is no current end customer. (Q1–Q6)

## Solution

Provide a local Python CLI that accepts a natural-language research question and optional competitor, region, language, and depth parameters. It produces Markdown and JSON reports with traceable evidence, uncertainty, status, and execution metrics. Support both a single-agent baseline and a two-agent LangGraph workflow through the same public request and result contracts. The two-agent workflow can pause for optional human approval and resume from a durable checkpoint.

Release a working prototype at v0.1. The v1.0 portfolio edition adds the completed security and reliability gates, reproducible benchmark results, and public documentation, case studies, and a demo.

## User Stories

1. As a business researcher, I want to ask a question in natural language, so that I can investigate companies, products, and markets across industries.
2. As a researcher, I want to specify competitors and a region, so that results reflect the market I care about.
3. As a researcher, I want to select the report language and research depth, so that the output suits the audience and the question.
4. As a researcher, I want a summary and a structured comparison, so that I can assess features, pricing, audiences, advantages, and limitations.
5. As a report reader, I want a source URL, title, retrieval date, and relevant excerpt for material claims, so that I can verify the evidence.
6. As a report reader, I want to distinguish observed facts, inferences, and unknowns, so that I can judge the strength of a conclusion.
7. As a developer, I want Markdown and JSON for the same run, so that I can inspect findings manually and process them programmatically.
8. As a developer, I want outputs grouped by execution ID, so that I can locate and compare the artifacts from a run.
9. As an operator, I want configurable time, token, call, source, tool, and review limits, so that I can bound a run's work.
10. As an operator, I want explicit failure and incomplete outcomes, so that I can identify exhausted budgets, review failures, or unavailable tools.
11. As a human reviewer, I want to pause an eligible run for approval and resume it later, so that I can review the result on my schedule.
12. As a human reviewer, I want a rejected result to remain unapproved, so that readers can trust the report status.
13. As a maintainer, I want read-only external tools with per-agent permissions, so that each agent can access only the capabilities it needs.
14. As a maintainer, I want provider details behind a small application interface, so that model providers can be added later without changing core contracts.
15. As an evaluator, I want both modes to use comparable tasks, tools, models, and budgets, so that the benchmark isolates the effect of the workflow as far as practical.
16. As an evaluator, I want frozen fixtures and separately reported live-search runs, so that I can distinguish reproducible results from live-source variability.
17. As an evaluator, I want structural checks, an independent LLM Judge, and human sample validation, so that I can assess both contract compliance and report quality.
18. As an evaluator, I want run-level quality, cost, and latency data with provenance, so that I can reproduce and interpret the comparison.
19. As a contributor, I want tickets, acceptance criteria, and a documented branch and PR workflow, so that I can implement and review a vertical slice independently.
20. As a maintainer, I want independent review, passing required checks, and human approval before merging, so that changes to `main` receive consistent scrutiny.
21. As a portfolio reader, I want a quickstart, demo, architecture artifacts, and case studies, so that I can inspect the system and understand the trade-offs.

## Implementation Decisions

### Public contract and workflow

- Validate a structured `ResearchRequest` from the CLI. Both modes expose the same request and result contract, tool capabilities, comparable execution limits, and mandatory structural and safety checks. A comparison of Trello, Asana, and ClickUp is a representative use case. (Q7–Q14, Q23, Q38)
- Reports include an executive summary, comparisons, conclusions, evidence, uncertainty and limitations, execution status, and metrics. Flag unsupported material claims. Persist Markdown and JSON locally by execution ID and exclude raw and sensitive artifacts from Git. (Q9–Q11, Q44, Q53)
- The multi-agent flow validates the request, initializes workflow state, runs Research & Analysis, runs Reviewer, and applies a deterministic quality gate. Reviewer can inspect sources using its own permissions. The workflow decides approval using review feedback and deterministic checks. On failure, send structured feedback for correction while budget remains. Default to two correction cycles after initial review. Exhaustion produces an explicitly incomplete result. (Q15–Q24)
- Human approval of a research result is configurable. On a successful quality gate, optionally pause for approval and resume using SQLite. Human rejection prevents publication as an approved report. Checkpoints hold current-run state only. The single-agent mode shares mandatory structural and safety checks and the result contract. (Q12, Q24, Q52)
- Treat source content as untrusted. Apply an explicit MCP server allowlist and enforce per-agent tool permissions, read-only external access, timeouts, bounded transient retries, and execution budgets in code. Stop initiating calls after a budget is exhausted. Record estimated cost and report execution failures explicitly. Exclude arbitrary shell and code tools from runtime. (Q14, Q32, Q40–Q43)

### Architecture and tooling

Use the working name `competitive-intelligence-agent`, with `competitive_intelligence` as the proposed package and `cia` as the proposed CLI command. Defer branding until v1.0. (Q75)

| Boundary | Responsibility |
|---|---|
| Domain | Entities, value objects, and business rules |
| Application | Research use cases, agent logic, ports, quality policies, and single-agent baseline |
| Infrastructure | LangGraph, LiteLLM, MCP, Tool Registry, SQLite checkpoints, structured logging, and external adapters |
| Presentation | Typer CLI and deterministic Markdown and JSON reporters |
| Composition root | Configuration and wiring of concrete adapters |

- Use Clean Architecture with inward dependencies and provider-independent core objects. Build vertical slices with TDD. Keep agent logic independent of LangGraph. Use Pydantic for structured contracts and Pydantic Settings, YAML, and environment variables for configuration and secrets. Configure each agent's model independently. (Q15, Q20, Q25–Q27, Q45, Q54, Q69)
- Use Python 3.12, uv with a committed lockfile, Ruff, mypy, and Typer. Version prompts in Markdown. Use a minimal LLM interface implemented with the LiteLLM SDK and validate OpenAI first. Use the official MCP Python SDK with native Python tools and provider-independent external web search. Select the existing search/fetch MCP server after the PoC. (Q25–Q32, Q47–Q51, Q80)
- Keep application, evaluations, tests, configuration, and documentation in one public MIT-licensed repository. Review third-party licenses and exclude private data, IP, and secrets. Keep evaluation workflows separate from runtime review. (Q33–Q36, Q46, Q56, Q58–Q59, Q74, Q82)

### Development workflow and Git

- Use GitHub Issues and Projects for backlog and dependencies. After specification approval, derive tickets and obtain human approval before implementation. Work sequentially initially. Use Codex as the primary coding tool and maintain Copilot compatibility. Planning, Implementation, and Review agents use native orchestration and reviewed skills. Implementation uses TDD, and Review works from independent context, the approved specification, and the diff. Require human approval for critical or architectural changes. Track milestone retrospectives and development evidence. (Q60–Q74, Q85)
- Use one short-lived `<type>/<issue-number>-<short-description>` branch per GitHub Issue. Require a PR, independent review, successful mandatory CI checks, and human approval before a squash merge into linear `main`. Disable auto-merge and delete feature branches after merge. Prevent direct pushes, force pushes, and deletion of `main` where GitHub permissions and protection rules allow. The GitHub ruleset is temporarily disabled. Applying and verifying the approved protections is pending. (Q86–Q90, Q97–Q100)
- Use Conventional Commits 1.0.0 for commit subjects and PR titles, with `<type>(<scope>): <description>` and any applicable breaking-change marker. Use the approved type and scope lists in `DISCOVERY.md`. Write descriptions in English with a lowercase imperative verb, omit the trailing period, and aim for a subject of at most 72 characters. Use optional bodies to explain why and reference issues when applicable. Mark breaking changes according to the standard and exclude sensitive information. Each implementation PR links its issue and includes a summary, implementation details, testing evidence, acceptance criteria, and known limitations. Its title and description provide the basis for the squash commit message. (Q91–Q100)
- Include canonical `AGENTS.md` guidance, consistent complementary Copilot instructions, a PR template, and a GitHub Actions PR-title check in the scaffolding backlog. Verify and pin chosen skills, including their licensing and dependencies, before installation. Commitizen and Release Please are future considerations. (Q64–Q67, Q105–Q108)
- Use Semantic Versioning 2.0.0. The proposed manual `0.x` strategy is to tag `v0.1.0` after M3 meets prototype acceptance, use `0.x` minor releases for capability changes and patches for compatible fixes, and tag `v1.0.0` after M7 and portfolio acceptance. Document compatibility changes in release notes. After v1.0, use Conventional Commits to support version increments. Defer automated releases and changelog generation. (Q76, Q101–Q104)

## Testing Decisions

Use Pytest and verify observable behavior at the highest practical boundary. The repository has no application or test suite yet. The following test boundaries are proposed for review with this draft.

| Test boundary | Acceptance evidence |
|---|---|
| Public CLI and report outputs | Valid, invalid, and incomplete runs have documented outcomes. Both modes emit valid JSON and Markdown, with consistent evidence and run status. Reuse the same fixture-driven cases across modes. |
| Research workflow boundary | With controlled model and tool responses, verify review feedback, bounded corrections, approval and rejection, durable pause/resume, and budget exhaustion. Confirm no new calls begin after exhaustion. |
| External tool and provider adapters | Use offline fixtures to verify contracts, allowlists, permissions, prompt-injection protections, timeouts, and bounded retries. Start live smoke tests only after the basic protections are in place. |
| Evaluation harness | Verify reproducible fixture execution, separate live results, comparable configuration, and correct run-level metrics and provenance. |

- Run deterministic checks on every PR. Trigger real API evaluations manually via a separate workflow. Enforce structural and safety gates and treat semantic scores as comparative until calibrated. (Q33–Q44, Q56)
- Run five scenarios with documented requirements, reference evidence, and rubrics. Run each scenario three times per architecture for 30 primary benchmark runs. Keep the LLM Judge independent of the runtime Reviewer, validate a human sample, and report fixture and live results separately. Treat comparison results as exploratory. (Q33–Q38)
- Record factual correctness against evidence, coverage, grounding, relevance, completion, schema validity, tool errors, revisions, latency, LLM calls, tokens, and estimated cost. Record model and prompt versions, configuration, code revision, and fixture provenance. Publish results in Markdown and JSON, including failures and uncertainty. (Q23, Q36–Q44)

## Out of Scope

- Hosted application, web API, frontend, cloud deployment, and Docker for v1.0. Run locally first. (Q13, Q55, Q57, Q83)
- Additional provider implementations, automatic provider fallback, cross-investigation semantic memory, an LLM Supervisor, and extra runtime agents without evaluation evidence.
- A custom web-search MCP server, Langfuse, and a custom LangGraph workflow for development agents.
- Parallel development during initial milestones and automated release or changelog management.
- Creating tickets, installing dependencies, enabling the GitHub ruleset, or implementing code during this specification review.

## Further Notes

### Milestones and acceptance

| Milestone | Target hours | Exit criteria |
|---|---:|---|
| M0 | 3 | Approved specification, backlog, development scaffolding, and initial CI |
| M1 | 5 | First CLI vertical slice with structured contracts, a single-agent flow, simulated tools, and tests |
| M2 | 4 | Existing MCP search PoC, traceable evidence, and a permissioned Tool Registry. Basic secrets protection, read-only access, and execution limits precede real external calls. |
| M3 | 8 | v0.1 prototype with a two-agent LangGraph workflow, SQLite checkpoints, quality gates, and bounded corrections |
| M4 | 8 | Durable pause/resume for optional human approval, reliability and security hardening, and failure tests |
| M5 | 12 | Five benchmark scenarios, fixtures, independent Judge, human sample validation, and 30 primary runs |
| M6 | 5 | Integration and end-to-end checks, structured logging, engineering review, and CI |
| M7 | 5 | v1.0 quickstart, both runnable modes, public benchmark results, README, ADRs, diagrams, demo video, and two case studies |

The roadmap targets 20 hours to v0.1 and 50 cumulative hours to v1.0. Begin with a USD 15 API budget and validate feasibility through smoke tests before benchmarks. v1.0 acceptance requires the approved CLI and output contracts, actual MCP integration, checkpoint-based optional approval, enforced permissions and budgets, completed security and benchmark evidence, and the portfolio deliverables. The case studies cover multi-agent reliability and AI-native development, including trade-offs and negative results. The roadmap reserves v2.0 for the advanced edition. Keep v1.0 feature scope frozen except for necessary security, correctness, and delivery changes. (Q4, Q76–Q84)

### Open implementation decisions

- Select the MCP server after testing licensing, source retrieval quality, safety, and cost. Choose OpenAI model IDs after checking tool calling and structured output.
- Confirm the CLI flags, schema fields, failure statuses, exit codes, and report layout.
- Set numeric budgets, timeout/retry policy, and safe checkpoint/resume behavior, including how to avoid duplicated tool calls where feasible. Track API costs as estimates.
- Select the five scenarios, frozen fixtures, rubrics, and human sample. Calibrate semantic thresholds before promoting them to gates.
- Verify dependencies, skill versions and discovery, GitHub permissions, and pending repository protection. Define the precise required CI check names when workflows exist.
- Review the proposed test boundaries and manual `0.x` release policy before using them as implementation criteria.
