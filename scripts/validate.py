
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import textwrap
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml


SCHEMA_VERSION = 2


@dataclass
class StepResult:
    name: str
    tier: str
    command: str
    status: str  # pass|fail|skip
    exit_code: int
    started_at: str
    ended_at: str
    duration_seconds: float
    stdout_path: str
    stderr_path: str
    excerpt: str
    artifacts: List[str]
    skip_reason: Optional[str]


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def tail_lines(text: str, n: int) -> str:
    lines = text.splitlines()
    if len(lines) <= n:
        return text.strip()
    return "\n".join(lines[-n:]).strip()


def run_cmd(cmd: str, cwd: Path, stdout_path: Path, stderr_path: Path, timeout: Optional[int] = None) -> tuple[int, str]:
    """Run command, capture to files, return (exit_code, excerpt)."""
    with open(stdout_path, "w", encoding="utf-8") as out, open(stderr_path, "w", encoding="utf-8") as err:
        p = subprocess.run(
            ["bash", "-lc", cmd],
            cwd=str(cwd),
            stdout=out,
            stderr=err,
            text=True,
            timeout=timeout,
        )

    excerpt = ""
    try:
        stderr_text = stderr_path.read_text(encoding="utf-8", errors="replace")
        if stderr_text.strip():
            excerpt = tail_lines(stderr_text, 80)
        else:
            stdout_text = stdout_path.read_text(encoding="utf-8", errors="replace")
            excerpt = tail_lines(stdout_text, 80)
    except Exception as e:
        excerpt = f"(failed to read excerpt: {e})"

    return p.returncode, excerpt


def git_info(cwd: Path) -> dict:
    def sh(cmd: str) -> str:
        p = subprocess.run(["bash", "-lc", cmd], cwd=str(cwd), text=True, capture_output=True)
        if p.returncode != 0:
            return ""
        return p.stdout.strip()

    branch = sh("git rev-parse --abbrev-ref HEAD")
    head = sh("git rev-parse HEAD")
    dirty = bool(sh("git status --porcelain"))
    diffstat = sh("git diff --stat")
    return {"branch": branch, "head_sha": head, "is_dirty": dirty, "diffstat": diffstat}


def which(cmd: str) -> bool:
    import shutil
    return shutil.which(cmd) is not None


def read_default_profile_path(repo_root: Path) -> Path:
    # Read harness.toml without requiring a TOML parser dependency.
    # Minimal extraction: find line `profile = "..."` under [backpressure].
    toml_path = repo_root / "harness.toml"
    if not toml_path.exists():
        return repo_root / "backpressure" / "profiles" / "harness.yml"
    text = toml_path.read_text(encoding="utf-8")
    in_section = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            in_section = (s == "[backpressure]")
            continue
        if in_section and s.startswith("profile"):
            # profile = "path"
            parts = s.split("=", 1)
            if len(parts) == 2:
                val = parts[1].strip().strip('"').strip("'")
                return (repo_root / val).resolve()
    return repo_root / "backpressure" / "profiles" / "harness.yml"


def load_profile(profile_path: Path) -> Dict[str, Any]:
    data = yaml.safe_load(profile_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Profile must parse to an object: {profile_path}")
    return data


def step_skip(name: str, tier: str, cmd: str, reason: str) -> StepResult:
    now = iso_now()
    return StepResult(
        name=name,
        tier=tier,
        command=cmd,
        status="skip",
        exit_code=0,
        started_at=now,
        ended_at=now,
        duration_seconds=0.0,
        stdout_path="",
        stderr_path="",
        excerpt="(skipped)",
        artifacts=[],
        skip_reason=reason,
    )


def run_step(name: str, tier: str, cmd: str, repo_root: Path, art_dir: Path, timeout: Optional[int]) -> StepResult:
    s0 = iso_now()
    outp = art_dir / f"{name}.stdout.log"
    errp = art_dir / f"{name}.stderr.log"
    code, excerpt = run_cmd(cmd, repo_root, outp, errp, timeout=timeout)
    s1 = iso_now()
    dur = (datetime.fromisoformat(s1) - datetime.fromisoformat(s0)).total_seconds()

    status = "pass" if code == 0 else "fail"
    return StepResult(
        name=name,
        tier=tier,
        command=cmd,
        status=status,
        exit_code=code,
        started_at=s0,
        ended_at=s1,
        duration_seconds=dur,
        stdout_path=str(outp),
        stderr_path=str(errp),
        excerpt=excerpt,
        artifacts=[],
        skip_reason=None,
    )


def write_failure_packet(art_dir: Path, *, run_id: str, failed_step: StepResult, cwd: Path) -> Path:
    fp = art_dir / "failure_packet.md"
    repro = art_dir / "repro.sh"
    repro.write_text(
        """#!/usr/bin/env bash
set -euo pipefail

# Reproduction script generated by scripts/validate.py
# Run from repo root.

""" + f"{failed_step.command}\n",
        encoding="utf-8",
    )
    try:
        os.chmod(repro, 0o755)
    except Exception:
        pass

    fp.write_text(
        textwrap.dedent(f"""        # Failure Packet

        **Run ID:** `{run_id}`  
        **Repo cwd:** `{cwd}`  
        **Failed step:** `{failed_step.name}` (tier: `{failed_step.tier}`)  
        **Command:** `{failed_step.command}`  
        **Exit code:** `{failed_step.exit_code}`

        ## Reproduce
        ```bash
        cd {cwd}
        {failed_step.command}
        ```

        Or run:
        ```bash
        {repro}
        ```

        ## Artifacts
        - validation.json: `{art_dir / "validation.json"}`
        - stdout: `{failed_step.stdout_path}`
        - stderr: `{failed_step.stderr_path}`
        - repro script: `{repro}`

        ## Error excerpt
        ```
        {failed_step.excerpt}
        ```

        ## Suggested next actions (generic)
        - Fix the earliest failing tier first (hooks/types before tests).
        - If this is a hooks failure and you have `prek`, prefer:
          - `prek run --all-files`
        - If environment looks suspicious, run `./scripts/doctor.sh`.
        - Keep the fix minimal; do not refactor unrelated code.
        """),
        encoding="utf-8",
    )
    return fp


def short_rand(n: int) -> str:
    import random, string
    return "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(n))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifacts-dir", default=None, help="Root dir for validation artifacts (default from harness.toml)")
    ap.add_argument("--profile", default=None, help="Backpressure profile YAML path (default from harness.toml)")
    ap.add_argument("--continue-on-fail", action="store_true", help="Do not fail-fast; run all steps")
    args = ap.parse_args()

    repo_root = Path(__file__).resolve().parents[1]

    profile_path = Path(args.profile).resolve() if args.profile else read_default_profile_path(repo_root)
    profile = load_profile(profile_path)
    profile_name = str(profile.get("name", "unknown"))

    # Resolve artifacts dir
    if args.artifacts_dir:
        artifacts_root = Path(args.artifacts_dir)
    else:
        artifacts_root = repo_root / "artifacts" / "validation"

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + short_rand(6)
    art_dir = artifacts_root / run_id
    art_dir.mkdir(parents=True, exist_ok=True)

    started_at = iso_now()
    steps: List[StepResult] = []

    # Ensure scratch dir for profile-defined steps that want a stable location
    scratch = artifacts_root / "_scratch"
    scratch.mkdir(parents=True, exist_ok=True)

    for step in profile.get("steps", []):
        name = str(step["name"])
        tier = str(step.get("tier", "obs"))
        cmd = str(step["command"])
        fatal = bool(step.get("fatal", True))
        timeout = step.get("timeout_seconds")
        requires = step.get("requires") or []
        if not isinstance(requires, list):
            requires = []

        missing = [r for r in requires if not which(r)]
        if missing:
            steps.append(step_skip(name, tier, cmd, reason=f"missing executables: {', '.join(missing)}"))
            continue

        sr = run_step(name, tier, cmd, repo_root, art_dir, timeout=timeout)
        steps.append(sr)

        if sr.status == "fail" and fatal and not args.continue_on_fail:
            break

    ended_at = iso_now()
    duration = (datetime.fromisoformat(ended_at) - datetime.fromisoformat(started_at)).total_seconds()

    g = git_info(repo_root)
    env = {
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "platform": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "executable": sys.executable,
        "argv": sys.argv,
    }

    failed_step = next((s for s in steps if s.status == "fail"), None)
    status = "fail" if failed_step else "pass"

    failure_packet_path = None
    if failed_step:
        failure_packet_path = str(write_failure_packet(art_dir, run_id=run_id, failed_step=failed_step, cwd=repo_root))

    payload = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "profile": {"path": str(profile_path), "name": profile_name},
        "trace": None,
        "started_at": started_at,
        "ended_at": ended_at,
        "duration_seconds": duration,
        "cwd": str(repo_root),
        "git": g,
        "environment": env,
        "steps": [asdict(s) for s in steps],
        "summary": {
            "status": status,
            "failed_step": failed_step.name if failed_step else None,
            "warnings": [],
            "artifacts_dir": str(art_dir),
            "validation_json": str(art_dir / "validation.json"),
            "failure_packet": failure_packet_path,
        },
    }

    (art_dir / "validation.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"validation: {status.upper()}  run_id={run_id}")
    print(f"profile: {profile_name} ({profile_path})")
    print(f"artifacts: {art_dir}")
    if failed_step:
        print(f"failed: {failed_step.name} (tier={failed_step.tier})")
        print(f"failure_packet: {failure_packet_path}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
