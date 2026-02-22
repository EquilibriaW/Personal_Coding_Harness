
# ADRs (Architectural Decision Records)

Keep ADRs short. Every ADR is a constraint that agents must obey.

## ADR-0001: GitHub PRs are the only human diff UI
Use GitHub PRs for diffs, inline comments, approvals. Harness manages labels and PR lifecycle.

## ADR-0002: PR labels implement a strict state machine
Exactly one `ai:*` state label at a time. Harness enforces legality of transitions.

## ADR-0003: Domain logic is side-effect free
All side effects (git, GitHub API, subprocess, Codex, sandbox APIs) live behind ports/adapters. Domain has no IO.

## ADR-0004: Backpressure is a first-class product requirement
The system must provide automated feedback on correctness/quality so humans don’t spend time on trivialities.

## ADR-0005: Hooks are the first backpressure layer, not the only layer
Hooks catch hygiene; types/build/tests/browser/runtime are additional layers.

## ADR-0006: Validation artifacts are canonical
`./scripts/validate.sh` is canonical and must emit:
- validation.json (machine-readable)
- failure_packet.md + repro.sh on failure

## ADR-0007: Reviewer lane is serialized (FIFO) in v1
Review throughput is intentionally limited to keep standards consistent.

## ADR-0008: Human attention is protected by hard limits
Enforce `max_ready_for_human_prs` and pause new scheduling when exceeded.

## ADR-0009: Plans and backpressure profiles are first-class artifacts
Plans define work decomposition; profiles define feedback loops to enable self-debugging.

## ADR-0010: Execution is sandboxed behind a pluggable backend
Command execution (build/tests/browser) runs in an isolated environment selected by config.
