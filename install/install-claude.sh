#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$HOME/.claude/skills/carroussel"
cp -R "$ROOT/skill/." "$HOME/.claude/skills/carroussel/"
echo "Installed Claude skill: $HOME/.claude/skills/carroussel"
echo "Next: python $HOME/.claude/skills/carroussel/scripts/setup_identity.py"
