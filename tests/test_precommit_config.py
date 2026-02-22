
from __future__ import annotations

from pathlib import Path
import yaml


def test_precommit_config_is_valid_yaml():
    p = Path(".pre-commit-config.yaml")
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    assert "repos" in data
