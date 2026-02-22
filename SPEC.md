
# Harness Engineering System — Spec (v1)

## One-liner
A controller that converts **Specs → Plans → Parallel worktrees → Backpressure loops → Automated review queue → Ready-for-human PRs**, using strict mechanical constraints so agents can self-correct and you don’t drown in diffs.

## Design mantra
> Human attention is the most expensive backpressure.  
> Spend it on architecture, intent, and risk — not on hygiene or missing imports.

Therefore:
- Fast automated checks (hooks, lint, schemas) happen **early and often**.
- Slower checks (tests, smoke, browser) happen **before ready-for-human**.
- Humans only see PRs after automated feedback has converged.

## Goals
1. **Higher abstraction**: approve intent/architecture/acceptance, not endless diffs.
2. **Agent self-debugging**: failures yield exact repro commands + structured artifacts + failure packets.
3. **Backpressure everywhere**:
   - correctness backpressure (build/test failures)
   - quality backpressure (types, lint, architecture gates)
   - experiential backpressure (browser/UI, IO failures)
   - throughput backpressure (caps to protect attention)
4. **GitHub PRs are the diff UI**; harness manages labels, queueing, and lifecycle.
5. **Auditable state**: each task/attempt/review is persisted and reconstructible.
6. **Sandboxed execution**: command execution happens in an isolated environment (pluggable backend).

## Non-goals
- Custom diff viewer UI
- Replacing CI
- Auto-merge by default

## PR state machine (labels)
Exactly one state label at a time:

- `ai:queued`
- `ai:implementing`
- `ai:self-check`
- `ai:pr-opened` (Draft)
- `ai:review-queued`
- `ai:reviewing`
- `ai:needs-fixes`
- `ai:ready-for-human`
- `ai:merged`
- `ai:abandoned`

Humans only review `ai:ready-for-human`.

## Backpressure design
See:
- `docs/architecture/backpressure.md`
- `docs/architecture/sandbox.md`
- `docs/architecture/observability_langsmith.md`
- `backpressure/profiles/profile_format.md`

## Acceptance criteria for v1
1. Given a plan with ≥5 tasks, run ≥3 implementers in parallel (isolated worktrees).
2. Each task produces a Draft PR with correct labels and a validation summary in the PR body.
3. Every commit update is automatically enqueued for review (debounced).
4. Reviewer lane is FIFO (serialized), posts a structured rubric, and sets `ai:needs-fixes` or `ai:ready-for-human`.
5. Harness enforces `max_ready_for_human_prs` and pauses scheduling when exceeded.
6. Every failure produces a **Failure Packet** (repro commands + artifact pointers + excerpts).
7. Backpressure profiles exist and are validated by schema.
8. Sandbox backend is selectable:
   - local subprocess backend works out of the box
   - E2B/Firecracker backend is supported behind an optional dependency + API key
