
# Building Harness with Codex worktrees (multi-agent)

This document specifies the intended *development workflow* for building this project
using multiple Codex agents in parallel, each in its own git worktree, plus an integrator agent.

## Roles
### Implementer agents (parallel)
- Each implementer owns **one plan task** (e.g., T040).
- They operate in a dedicated worktree + branch.
- They must keep PRs small and within `owned_paths`.

### Integrator agent (serialized)
- The integrator agent merges completed PRs, resolves conflicts, and maintains overall coherence.
- The integrator should *not* do major feature work; it is a merge+polish+consistency role.

## Worktree conventions
You can use plain git worktree or a helper like Worktrunk.
The important invariant:

- One worktree == one task branch.

Naming:
- Worktree dir: `wt/<task_id>-<short_title>`
- Branch: `ai/<task_id>-<short_title>`

## Implementer agent workflow (per task)
1. Create worktree
2. Read: `SPEC.md`, `AGENTS.md`, relevant docs/architecture, and the plan task section.
3. Make changes only in `owned_paths`.
4. Run: `./scripts/validate.sh` until green.
5. Commit with message: `T###: <summary>`
6. Open Draft PR (or push branch for later PR creation).
7. Put in PR body:
   - validation run id + artifact path
   - short summary
   - review hints

## Integrator agent workflow
The integrator agent operates on an "integration worktree" (often main branch).

Responsibilities:
- Pull latest main
- Merge PR branches in priority order (usually FIFO)
- Resolve conflicts using ADRs and quality gates as constraints
- Re-run `./scripts/validate.sh`
- Update docs if system behavior changed
- Ensure labels/state are correct (if/when harness labels are used)

## Merge strategy
Default:
- rebase onto latest main (keeps history clean)
- or squash merge if you want "one commit per task"

Conflict rule:
- prefer ADRs and SPEC over agent code preferences
- keep the smallest change that satisfies acceptance criteria

## Backpressure enforcement during development
- Implementers should not ask integrator to fix lint/types/test failures.
- The integrator only resolves cross-branch conflicts and repo-wide consistency.
