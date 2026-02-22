
# Hooks as fast backpressure (prek / pre-commit)

Pre-commit-style hooks are the **cheapest** and **highest ROI** backpressure layer:
- they run automatically at commit time
- they can be invoked manually on demand (`--all-files`, `--directory`, etc.)
- they catch hygiene and schema errors before review

This repo uses a standard `.pre-commit-config.yaml` so you can run:
- `prek run ...` OR
- `pre-commit run ...`

## How the harness should use hooks
In a worktree lifecycle:
1. Install hooks in the worktree (`prek install` preferred).
2. Use hooks as the first convergence loop before slower tests.
3. In `./scripts/validate.sh`, run hooks for deterministic parity with CI.

## Hook selection philosophy
- Prefer hooks with excellent error messages and fast runtime.
- Keep commit hooks fast; push slow checks into validation/CI.
