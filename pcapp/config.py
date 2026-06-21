"""Persistent configuration for the Control Center.

Settings are stored as JSON in the user's home directory so they survive
across runs. Everything degrades gracefully: a missing or corrupt file just
falls back to the defaults.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict

# Location of the config file. Can be overridden for tests via the
# CURSED_ISLAND_CONFIG environment variable.
DEFAULT_CONFIG_PATH = Path.home() / ".cursed_island" / "config.json"

DEFAULTS: Dict[str, Any] = {
    "language": "en",
    # Per-module enabled state is filled in lazily by the toolkit so new
    # modules default to "off" without needing a config migration.
    "modules": {},
    "api_keys": {
        "openai": "",
        "claude": "",
    },
    # GitHub token is read from the GITHUB_TOKEN env var by default; storing
    # it here is optional and discouraged.
    "github": {
        "default_owner": "",
        "default_private": True,
    },
}


def config_path() -> Path:
    override = os.environ.get("CURSED_ISLAND_CONFIG")
    return Path(override) if override else DEFAULT_CONFIG_PATH


def _deep_merge(base: Dict[str, Any], overlay: Dict[str, Any]) -> Dict[str, Any]:
    """Merge ``overlay`` into a copy of ``base`` recursively."""
    result = dict(base)
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load() -> Dict[str, Any]:
    """Load configuration, falling back to defaults on any error."""
    path = config_path()
    if not path.exists():
        return json.loads(json.dumps(DEFAULTS))  # deep copy
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("config root is not an object")
    except (json.JSONDecodeError, OSError, ValueError):
        return json.loads(json.dumps(DEFAULTS))
    return _deep_merge(DEFAULTS, data)


def save(config: Dict[str, Any]) -> Path:
    """Persist ``config`` to disk, creating parent directories as needed."""
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2, sort_keys=True), encoding="utf-8")
    return path
