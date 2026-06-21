#!/bin/bash
# SessionStart hook for Claude Code on the web.
# This project is pure standard-library Python, so there is nothing to install.
# We make the package importable and verify the toolchain so tests/linters run
# without surprises. Idempotent and non-interactive.
set -euo pipefail

# Make the `pcapp` package importable from the repo root in this session.
echo 'export PYTHONPATH="${CLAUDE_PROJECT_DIR:-.}"' >> "$CLAUDE_ENV_FILE"

# Sanity check: confirm a usable Python is present.
if command -v python3 >/dev/null 2>&1; then
  python3 --version
else
  echo "warning: python3 not found on PATH" >&2
fi
