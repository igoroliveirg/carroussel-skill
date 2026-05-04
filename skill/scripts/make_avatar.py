"""Pre-process a portrait into a clean circular avatar PNG for the carroussel skill.

Usage:
  python skill/scripts/make_avatar.py --src /path/to/profile.jpg --out ~/.carroussel/avatar_circle.png
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def make_avatar(src: str, out: str, size: int = 512, face_top_bias: float = 0.02) -> str:
    img = Image.open(Path(src).expanduser()).convert("RGBA")
    W, H = img.size
    side = min(W, H)
    left = (W - side) // 2
    top = max(0, int(H * face_top_bias))
    right = left + side
    bottom = top + side
    if bottom > H:
        bottom = H
        top = bottom - side

    img_sq = img.crop((left, top, right, bottom)).resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)

    result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    result.paste(img_sq, (0, 0), mask)
    out_path = Path(out).expanduser()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(out_path, "PNG")
    print(f"Saved: {out_path} ({size}x{size}, transparent circular)")
    print(f"Source: {src} ({W}x{H})")
    print(f"Crop: left={left} top={top} side={side}")
    return str(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", required=True, help="Path to the user's profile/headshot image")
    parser.add_argument("--out", default="~/.carroussel/avatar_circle.png", help="Output circular PNG")
    parser.add_argument("--size", type=int, default=512)
    parser.add_argument("--face-top-bias", type=float, default=0.02)
    args = parser.parse_args()
    make_avatar(args.src, args.out, args.size, args.face_top_bias)


if __name__ == "__main__":
    main()
