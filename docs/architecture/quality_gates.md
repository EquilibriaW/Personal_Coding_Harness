
# Quality gates (mechanical constraints)

These are constraints we prefer to enforce mechanically (hooks, types, scripts, CI), not via human review.

## 1) Small diffs
- If a PR diff exceeds `max_diff_lines`, reject and request a plan split.

## 2) Task ownership
- Each task declares `owned_paths`.
- A PR must not modify paths outside `owned_paths` unless the plan is updated.

## 3) Layering boundaries (for this repo)
Intended layering:

- `src/harness/domain/` — pure domain (no IO)
- `src/harness/app/` — orchestration/services (calls ports)
- `src/harness/ports/` — interfaces for side effects (git, GitHub, sandbox)
- `src/harness/infra/` — adapters (subprocess, gh, sandbox APIs)
- `scripts/` — operational scripts (validate/doctor)

## 4) Reproducibility
- Every failure must produce `repro.sh` + `failure_packet.md` in artifacts.
- Validation commands must be stable and documented.
