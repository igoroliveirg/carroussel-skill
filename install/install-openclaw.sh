#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$HOME/.openclaw/skills/carroussel"
cp -R "$ROOT/skill/." "$HOME/.openclaw/skills/carroussel/"
echo "Installed OpenClaw skill: $HOME/.openclaw/skills/carroussel"
echo "Next: python $HOME/.openclaw/skills/carroussel/scripts/setup_identity.py"
