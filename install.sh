#!/usr/bin/env bash
set -euo pipefail
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(command -v python3 || command -v python || true)"
if [[ -z "$PY" ]]; then
  echo "ERROR: Python 3.8+ not found." >&2
  exit 1
fi
"$PY" "$REPO_DIR/scripts/install_universal.py" --global --doctor "$@"
if [[ -f "$HOME/.skill-agent/scripts/unified_engine.py" ]]; then
  "$PY" "$HOME/.skill-agent/scripts/unified_engine.py" check-repo --cwd "$HOME/.skill-agent"
fi
