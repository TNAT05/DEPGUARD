# DepGuard: Preventing Hallucinated and Vulnerable Package Installs by AI Coding Agents

> **Status: early planning.** This repository currently contains only the project skeleton and
> documentation placeholders. No features have been implemented.

## Problem statement

AI coding agents can suggest or run package installs for packages that do not exist
("hallucinated" packages) or that carry known vulnerabilities, which exposes projects to
supply-chain risk (for example, malicious packages registered under hallucinated names).

## Project objectives

- Intercept package installation requests made by AI coding agents.
- Verify that requested packages exist in the package registry.
- Check packages for known vulnerabilities.
- Assess package risk.
- Apply configurable security policies to allow, warn about or block installs.

Detailed, approved requirements will live in `docs/SRS_v1.0_Draft.md`. The SRS defines which
items are **core** scope and which are **extended** scope.

## Proposed solution

A dependency-governance system that sits between an AI coding agent and the package manager:
it verifies each requested package, queries vulnerability data, computes a risk assessment and
evaluates the result against configurable policies. The architecture is a proposal and is not
final (see `docs/architecture/`).

## Initial technology stack (proposed, not final)

Python 3.12 · FastAPI · Pydantic · PyPI JSON API · OSV API · PostgreSQL · Redis (optional
initially) · LightGBM · scikit-learn · SHAP · MCP SDK · Docker · Pytest · Hypothesis ·
GitHub Actions · Ruff · PlantUML

## Repository structure

```
├── docs/            Project brief, SRS, architecture, API spec, test plan, project management
├── src/depguard/    Source package (interceptor, verification, vulnerability, risk_engine,
│                    policy_engine, alternatives, api, mcp_server, database, logging)
├── tests/           unit, integration, system, security, performance
├── experiments/     benchmark, datasets, configurations, runner, metrics, analysis, results
├── dashboard/       Dashboard (placeholder)
├── docker/          Container build files (placeholder)
├── scripts/         Helper scripts
├── research/        Literature review, research questions, methodology, references
├── .github/         CI workflow and issue templates
└── AGENTS.md        Rules for AI coding agents
```

## Development status

| Area | Status |
|------|--------|
| Repository skeleton and tooling | Done |
| Requirements (SRS) | Draft pending |
| Architecture | Proposed, not approved |
| Implementation | Not started |
| Experiments / results | None |

## Setup instructions

_To be completed once implementation begins._ Tooling is already configured: Python 3.12,
`pip install -e ".[dev]"`, `ruff check .`, `pytest`.

## License

See [LICENSE](LICENSE).
