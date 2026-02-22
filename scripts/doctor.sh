
#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "== Harness doctor =="
echo "repo: ${REPO_ROOT}"

fail=0

check_cmd () {
  local name="$1"
  if command -v "$name" >/dev/null 2>&1; then
    echo "OK  : ${name} -> $(command -v "$name")"
  else
    echo "MISS: ${name} not found in PATH"
    fail=1
  fi
}

check_opt () {
  local name="$1"
  if command -v "$name" >/dev/null 2>&1; then
    echo "OK  : ${name} -> $(command -v "$name")"
  else
    echo "INFO: ${name} not found (optional)"
  fi
}

check_cmd git
check_cmd python
check_cmd bash

check_opt gh
check_opt codex
check_opt wt

# Hook runners (recommended)
check_opt prek
check_opt pre-commit

pyver="$(python -c 'import sys; print(".".join(map(str, sys.version_info[:3])))')"
echo "python: ${pyver}"

python scripts/doctor.py --quiet || fail=1

if [[ "${fail}" -ne 0 ]]; then
  echo ""
  echo "Doctor result: FAIL"
  exit 1
fi

echo ""
echo "Doctor result: PASS"
