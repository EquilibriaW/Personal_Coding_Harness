
# Integrator agent (merge+coherence) — spec

## Purpose
When multiple implementers work in parallel, correctness is not enough.
You need coherence:
- consistent abstractions
- consistent naming
- minimal duplication
- merged history that composes cleanly

The integrator agent provides this, as a serialized lane.

## Inputs
- A set of PRs/branches produced by implementer agents
- ADRs + SPEC (constraints)
- Validation artifacts from each PR

## Responsibilities
- Merge (or rebase) PRs onto main in a controlled sequence
- Resolve conflicts deterministically using ADRs as constraints
- Run validation after merges to catch composition failures
- Perform small coherence refactors ONLY when required for composition
- Update docs when system behavior changes

## Non-responsibilities
- Do not implement large new features (that belongs to implementers)
- Do not accept failing validation
- Do not paper over failures by disabling checks

## Output
- A coherent main branch
- PRs updated/merged with validation passing
- Updated plan status (optional: a checklist file) so humans can track progress
