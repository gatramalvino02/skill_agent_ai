#!/usr/bin/env bash
set -euo pipefail

# Universal installer for Skill Agent (Linux / macOS)
# Usage: ./install.sh [target_dir] [additional setup_skill.py flags...]
# Example: ./install.sh . --adapters all --install-git-hook

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "$#" -eq 0 ]; then
  python3 "${SCRIPT_DIR}/scripts/setup_skill.py" "."
else
  python3 "${SCRIPT_DIR}/scripts/setup_skill.py" "$@"
fi
