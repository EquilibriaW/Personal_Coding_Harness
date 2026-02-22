
# Harness (personal engineering harness)

This repository is a **scaffold** for a personal "harness engineering" system:

- You author **specs + plans**
- The harness schedules tasks into **isolated worktrees**
- Implementer agents produce commits/PRs
- A **serialized reviewer lane** gates PRs
- You only review PRs that are marked **ready-for-human**

GitHub PRs are the UI for diffs. The harness is the **control plane**: constraints, feedback loops (backpressure), and queueing.

## Two key concepts

### 1) Backpressure (feedback loops)
Agents need **automated feedback** to self-correct:
- hooks (hygiene)
- types (typechecker)
- build/compile errors
- unit/integration tests
- browser/UI rendering checks (Playwright/CDP)
- runtime IO failures + logs/traces

Humans are the most expensive backpressure; we save that for architecture and risk.

### 2) Sandboxed execution
If agents can run commands, they can also run **untrusted code**. Run executions inside a sandbox:
- local subprocess (dev)
- containers (simpler, weaker isolation)
- microVMs (Firecracker) for strong isolation

This scaffold treats sandboxing as a **pluggable backend**.

## Quickstart (SSH-friendly)

### 0) Prereqs
- Python 3.11+
- git
- (recommended) GitHub CLI: `gh`
- (recommended) a hook runner:
  - `prek` (fast, single-binary alternative to `pre-commit`)
  - or `pre-commit`

### 1) Create a venv + install dev tools
```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
```

### 2) Install git hooks (optional but strongly recommended)
If you use `prek`:
```bash
prek install
```

If you use `pre-commit`:
```bash
pre-commit install
```

Hooks are configured in `.pre-commit-config.yaml`.

### 3) Run environment checks + validation
```bash
./scripts/doctor.sh
./scripts/validate.sh
```

Artifacts are written under:
- `artifacts/validation/<run_id>/...`

## Backpressure profiles
Validation is driven by a **profile**:

- `backpressure/profiles/harness.yml` (default for this repo)

You can add project-specific profiles (python backend, web frontend, etc.) and select them in `harness.toml`.

## Files you should read first
- `SPEC.md`
- `docs/architecture/ADRs.md`
- `docs/architecture/backpressure.md`
- `docs/architecture/precommit.md`
- `docs/architecture/sandbox.md`
- `docs/architecture/observability_langsmith.md`
- `docs/architecture/codex_worktrees.md`
- `docs/architecture/integrator_agent.md`
- `backpressure/profiles/profile_format.md`
- `docs/plans/plan_format.md`

## What’s intentionally missing
This scaffold does **not** fully implement the orchestrator yet. It provides:
- architectural constraints
- plan and profile formats (+ schemas)
- deterministic validation + failure packets
- sandbox abstraction stubs (local + E2B placeholder)

So a Codex agent can begin implementing the controller without you drowning in unreviewable code.
