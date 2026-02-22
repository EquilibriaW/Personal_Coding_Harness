
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass
class DoctorReport:
    ok: bool
    python_version: str
    platform: str
    executable: str
    has_git: bool
    has_gh: bool
    has_codex: bool
    has_wt: bool
    has_prek: bool
    has_pre_commit: bool
    timestamp: str


def build_report() -> DoctorReport:
    pyver = ".".join(map(str, sys.version_info[:3]))
    return DoctorReport(
        ok=sys.version_info >= (3, 11),
        python_version=pyver,
        platform=f"{platform.system()} {platform.release()} ({platform.machine()})",
        executable=sys.executable,
        has_git=shutil.which("git") is not None,
        has_gh=shutil.which("gh") is not None,
        has_codex=shutil.which("codex") is not None,
        has_wt=shutil.which("wt") is not None,
        has_prek=shutil.which("prek") is not None,
        has_pre_commit=shutil.which("pre-commit") is not None,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", dest="json_path", default=None, help="Write JSON report to this path")
    ap.add_argument("--quiet", action="store_true", help="Do not print report unless failing")
    args = ap.parse_args()

    report = build_report()
    data = asdict(report)

    if args.json_path:
        os.makedirs(os.path.dirname(args.json_path), exist_ok=True)
        with open(args.json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    if not args.quiet or not report.ok:
        print(json.dumps(data, indent=2))

    if not report.ok:
        print("ERROR: Python 3.11+ required.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
