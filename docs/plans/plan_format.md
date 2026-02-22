
# Plan format (`*.plan.yml`) — v1

Plans are the unit of work decomposition. A plan:
- defines a DAG of tasks
- assigns ownership boundaries (`owned_paths`)
- defines acceptance criteria and validation expectations

## Design rule: don't waste human backpressure
A plan must be written so agents can receive automated feedback:
- fast hooks/types are expected
- validation commands are explicit and reproducible
- acceptance criteria is checklist-style

## Location
Plans live under:
- `docs/plans/*.plan.yml`

## Schema
Validate plans with:
- `schemas/plan.schema.json`
