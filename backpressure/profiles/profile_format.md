
# Backpressure profile format (`backpressure/profiles/*.yml`) — v1

A backpressure profile defines **what checks run** (and in what order) to provide feedback to agents.

Profiles are meant to be:
- project-specific but composable
- machine-validated by schema
- easy to extend without changing code

## Files
- Profiles live in `backpressure/profiles/`
- Schema: `schemas/backpressure_profile.schema.json`
- Default profile is configured in `harness.toml` under `[backpressure].profile`.

## Schema
Top-level:
- `version` (1)
- `name` (string)
- `description` (string, optional)
- `steps` (array)

Step object:
- `name` (string, unique in profile)
- `tier` (string): hooks | types | build | unit | integration | browser | obs
- `command` (string): shell command executed via bash -lc
- `fatal` (bool): if true, a non-zero exit fails the run
- `timeout_seconds` (int, optional)
- `requires` (array[string], optional): executables that must exist; otherwise step is skipped

## Design notes
- Keep the early tiers fast.
- Prefer tools that can emit machine-readable output (JSON/JUnit) and store it as artifacts.
- Use profiles to standardize how agents debug across tasks.
