
# Backpressure and self-debugging

## Definition (practical)
Backpressure is **automated feedback** that forces convergence toward correctness/quality *without a human having to say “no”*.

If a human is rejecting work for missing imports, formatting, or obvious build errors, you’re burning your most expensive resource (attention) on things machines can enforce.

## Layers of backpressure (fast → slow)
1. **Hooks (fast):** hygiene + formatting + quick lint (prek/pre-commit).
2. **Types/static:** typechecker, schema validation, architecture boundary checks.
3. **Build/compile:** compile errors are strong feedback.
4. **Unit tests:** deterministic and fast.
5. **Integration/smoke:** IO and backend failures (logs matter).
6. **Browser/UI:** Playwright/CDP snapshots, traces, rendered-page assertions.
7. **Observability:** logs, screenshots, traces, repro scripts.

Humans are the final layer and should mostly adjudicate:
- architecture intent
- product behavior in ambiguous cases
- security/reliability risks

## Failure packets (how agents self-debug)
`./scripts/validate.sh` emits:
- `validation.json` (machine-readable summary)
- `failure_packet.md` (repro commands + excerpts + pointers)
- `repro.sh` (exact command to reproduce)

The harness should feed failure packets back into implementers and loop until green or escalation thresholds hit.
