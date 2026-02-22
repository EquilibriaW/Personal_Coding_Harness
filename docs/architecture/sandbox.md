
# Sandboxed execution (Firecracker / E2B / local)

## Why sandboxing is required
If agents can run commands, they can also run **untrusted code** (build scripts, test code, downloaded deps).
A sandbox:
- protects your host machine
- increases reproducibility
- enables parallel work without environment conflicts

## Firecracker microVMs
Firecracker runs workloads inside lightweight "microVMs" using KVM, aiming for VM isolation with container-like speed and a minimal attack surface.

## E2B as a Firecracker backend
E2B provides "secure cloud sandboxes" designed for AI agents, and (per their published architecture) uses Firecracker microVMs under the hood.
E2B sandboxes expose tools like running terminal commands, filesystem operations, and browser usage.

## Harness design: pluggable sandbox backend
The harness should define a single port:

- `Executor` / `SandboxRunner`:
  - create/destroy an environment (optional persistent session)
  - run commands with cwd/env/timeout
  - upload/download files (or mount/sync a worktree)
  - return structured results and artifact pointers

Backends (v1):
- `local`: subprocess runner on the host (dev only)
- `e2b`: remote sandbox runner (Firecracker-backed microVMs)
- `firecracker`: self-hosted microVM runner (optional; higher effort)

## Practical guidance
- Start with `local` for MVP.
- Add `e2b` once you need safe unattended command execution or browser tooling.
- Keep execution in sandbox but keep git operations on the host (worktrees remain local). The sandbox executes against a synced checkout.

See `src/harness/ports/executor.py` for the port and `src/harness/infra/` for adapter stubs.
