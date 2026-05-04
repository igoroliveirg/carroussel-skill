#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="${1:-$(pwd)}"
mkdir -p "$TARGET"
cat > "$TARGET/AGENTS.md" <<EOM
# Carroussel Skill Instructions

When the user asks for a carousel/carrossel, use the carroussel skill located at:

$ROOT/skill

Read in this order:
1. $ROOT/skill/SKILL.md
2. $ROOT/skill/references/script-format.md
3. $ROOT/skill/assets/prompt_template.txt when generating images

Before any public carousel, ensure author identity exists:

\`python $ROOT/skill/scripts/setup_identity.py\`

Use ~/.carroussel/identity.json for display_name, handle, language and avatar_path. Never reuse another creator's name, handle or avatar.

Generate slides with:

\`python $ROOT/skill/scripts/carousel.py --manifest <slides.json> --out <slides_dir> --quality medium\`
EOM
echo "Wrote $TARGET/AGENTS.md"
