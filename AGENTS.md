
# Agent Operating Rules (Harness repo)

This file is intentionally short. It is a map; the real source of truth is under `docs/` and `backpressure/`.

The best code is the code you don't write. The second best is the code that's obviously correct
The best change is the change you didn't make
Do not add low impact tests

## Golden rules
- **Small PRs only.** If the diff is > 300 lines, stop and propose a plan split.
- **Do not waste human backpressure.** Trivial issues must be caught by hooks/types/validation.
- **Respect architecture boundaries.** See `docs/architecture/ADRs.md` and `docs/architecture/quality_gates.md`.
- **Update docs when behavior changes.** Specs and plans are first-class artifacts.
- **No new dependencies** without an explicit note in the PR body (and rationale).

## Backpressure loop discipline
- Run fast backpressure early (hooks + types) and fix issues immediately.
- Only run slower tiers (integration/browser) once fast tiers are clean.
- Always attach artifact paths when reporting failures.

## How to run checks
- `./scripts/doctor.sh`
- `./scripts/validate.sh` (uses the active backpressure profile; see `harness.toml`)

## Output contract for tasks
When you think you are done, provide:
1) Path to the latest `artifacts/validation/<run_id>/validation.json`.
2) A short change summary (≤ 7 bullets).
3) How to review (exact `git show` / `git diff` commands and key files).
