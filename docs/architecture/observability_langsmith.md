
# Observability and logging (LangSmith-first)

## Goal
Make the harness *self-explaining* under failure and at scale:
- every task attempt should leave a trail of evidence
- the system should be debuggable without asking a human “what happened?”
- you should be able to answer: "why is this PR in needs-fixes?" quickly

LangSmith is the preferred backend for structured traces and run trees.
Local logs/artifacts still exist as the ground-truth for reproducibility.

## Why LangSmith
LangSmith provides a trace/run model ("runs" as spans) plus projects and querying.
It can be used with LangChain/LangGraph or independently via the SDK.  
The SDK is designed for tracing with batching/backgrounding to reduce app performance impact.  

## Canonical trace model for the harness
We represent *harness operations* as traces (run trees). Each trace is a tree of runs/spans.

### Project naming
Each git repo gets a LangSmith project name, default:

- `harness::<repo_name>`

Optionally include hostname/user for multi-machine setups:
- `harness::<repo_name>::<hostname>`

### Root run types
Use run_type values that LangSmith understands (e.g. tool/chain/llm/retriever/embedding/prompt/parser).
For harness, we generally use:
- `chain` for orchestration scopes (session/task/review)
- `tool` for side-effect steps (git, gh, sandbox exec, filesystem ops)

### Trace scopes and naming (recommended)
- **Harness session** (root): `harness.session` (chain)
  - metadata: git repo, base branch, config hash, hostname, user
- **Plan execution**: `harness.plan` (chain)
  - metadata: plan path, plan version
- **Task attempt**: `harness.task_attempt` (chain)
  - metadata: task_id, branch, worktree path, attempt number
- **Backpressure step**: `harness.check` (tool)
  - metadata: tier (hooks/types/build/unit/integration/browser/obs), command, timeout
  - attachments: stdout/stderr artifacts, failure packet path
- **Review run**: `harness.review` (chain)
  - metadata: pr number, head sha, rubric version
- **Merge/integration run**: `harness.merge` (tool/chain)
  - metadata: merge strategy, conflicts resolved

### Correlation IDs
Every trace/run should include:
- `run_id` (validation run id)
- `task_id`
- `pr_number` (when applicable)
- `git_head_sha`
- `worktree_name`

These must also be written into local `validation.json` / review packet JSON
so everything can be reconstructed offline.

## Data hygiene and redaction (non-negotiable)
Never send secrets to LangSmith:
- API keys, tokens, cookies
- `.env` content
- raw HTTP Authorization headers

Redaction policy:
- strip env keys matching: `*_KEY`, `*_TOKEN`, `*_SECRET`, `AUTH*`, `COOKIE*`
- truncate stdout/stderr excerpts to a bounded size (already done in validation artifacts)

## Failure visibility
On any failure:
- ensure a local Failure Packet exists (`failure_packet.md`, `repro.sh`)
- record in LangSmith the failing step, excerpt, and paths to artifacts
- in GitHub PR body, include:
  - validation run_id
  - artifact directory path
  - (optional) LangSmith trace URL

## Minimal instrumentation requirement (v1)
- Validation runs are traced (root: `harness.validation`)
- Orchestrator actions are traced (root: `harness.session`)
- Each sandbox command execution is a `tool` run with stdout/stderr excerpt pointers
