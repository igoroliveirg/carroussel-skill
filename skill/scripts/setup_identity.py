"""Interactive identity setup for the carroussel skill.

Creates ~/.carroussel/identity.json and optionally a circular avatar PNG.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def prompt(label: str, default: str | None = None, required: bool = True) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        value = input(f"{label}{suffix}: ").strip()
        if not value and default:
            return default
        if value or not required:
            return value
        print("Required.")


def main() -> None:
    out_dir = Path.home() / ".carroussel"
    out_dir.mkdir(parents=True, exist_ok=True)
    display_name = prompt("Display name to render on the X-style card")
    handle = prompt("Instagram/X handle to render (include @)")
    if not handle.startswith("@"):
        handle = "@" + handle
    language = prompt("Language", "pt-BR")
    voice = prompt("Default voice/niche (e.g. business stories, founder-led, finance)", "business stories")
    photo = prompt("Path to your profile photo/headshot for avatar", required=False)
    avatar_path = ""
    if photo:
        avatar_path = str(out_dir / "avatar_circle.png")
        script = Path(__file__).with_name("make_avatar.py")
        subprocess.run([sys.executable, str(script), "--src", photo, "--out", avatar_path], check=True)

    identity = {
        "display_name": display_name,
        "handle": handle,
        "language": language,
        "voice": voice,
        "avatar_path": avatar_path or None,
        "handle_spelling_note": "If the handle has unusual spelling, render it character-by-character exactly as configured. Do not auto-correct it.",
    }
    path = out_dir / "identity.json"
    path.write_text(json.dumps(identity, indent=2, ensure_ascii=False) + "\n")
    print(f"\nSaved identity: {path}")
    if not avatar_path:
        print("No avatar configured yet. Before generating, add avatar_path or rerun setup with a profile photo.")


if __name__ == "__main__":
    main()
