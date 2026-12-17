# ADR-001: Technology Stack

- **Status:** Proposed (not yet approved by the team)
- **Date:** 2026-12-17

## Context

DepGuard needs an API service, external data lookups (package registry and vulnerability data),
persistence, a risk model, agent integration and a testable, containerised workflow.

## Decision (proposed)

Python 3.12, FastAPI, Pydantic, PyPI JSON API, OSV API, PostgreSQL, Redis (optional initially),
LightGBM, scikit-learn, SHAP, MCP SDK, Docker, Pytest, Hypothesis, GitHub Actions, Ruff, PlantUML.

## Consequences

- Open items to decide in later ADRs: HTTP client library, PostgreSQL driver/ORM, migration tool.
- Dependencies are added only when needed (see `AGENTS.md`).

## Alternatives considered

_To be completed by the team._
