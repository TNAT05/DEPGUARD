# AGENTS.md — Instructions for AI Coding Agents

These rules apply to every AI coding assistant working in this repository.

## Rules

1. **Follow the approved SRS** (`docs/SRS_v1.0_Draft.md` until a final version is approved).
2. **Do not independently change the system architecture.** Propose changes and wait for approval.
3. **Do not invent experimental results.** No fabricated metrics, datasets, benchmarks or plots.
4. **Write tests** for all implemented functionality (`tests/`).
5. **Never commit secrets.** Use `.env` (git-ignored); only placeholders belong in `.env.example`.
6. **Maintain modular and readable code.** Keep components within their package under `src/depguard/`.
7. **Document significant architectural decisions** as ADRs in `docs/architecture/architecture_decisions/`.
8. **Do not introduce unnecessary dependencies.** Justify any new dependency and record it.
9. **Explain modifications before committing them.** Summarise what changes and why.
10. **Preserve existing project files.** Never overwrite or delete work without explicit approval.
11. **Ask for approval before making major scope changes.**

## Scope

The SRS distinguishes **core** scope from **extended** scope. Do not implement extended-scope
items, or let them affect core design, unless the team has explicitly approved it.

## Tooling

- Python 3.12; lint/format with Ruff (`ruff check .`, `ruff format .`); test with `pytest`.
- CI (`.github/workflows/ci.yml`) must pass before merging.

## Current status

Repository skeleton only. No application functionality has been implemented.
