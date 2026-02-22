
from __future__ import annotations

from pathlib import Path

from harness.profiles import load_profile, validate_profile_schema


def test_profile_conforms_to_schema():
    p = Path("backpressure/profiles/harness.yml")
    prof = load_profile(p)
    validate_profile_schema(prof)
