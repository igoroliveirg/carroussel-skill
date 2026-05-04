"""Carousel generation harness for the carroussel skill.

Reads a slide manifest JSON, fills the canonical Tallis Gomes prompt template
per slide, calls the OpenAI Images API (edit endpoint with a fixed avatar, or
generate endpoint when no avatar is provided), and saves PNGs to --out.

This is the image-generation step of the /carroussel pipeline. Upstream steps
(/pesquisa → script writing → /humanizer → make_avatar) produce the manifest;
this script consumes it.

Usage:
  # Generate every slide in the manifest
  python carousel.py \\
    --manifest ~/carrosseis/<topic>/humanized/slides.json \\
    --out ~/carrosseis/<topic>/slides/

  # Retry just specific slides (1-based indices, comma-separated)
  python carousel.py --manifest ... --out ... --only 2,3,10

Manifest schema (see references/script-format.md for full spec):
  {
    "topic": "...",
    "display_name": "the creator",
    "handle": "@yourhandle",
    "handle_spelling_note": " — render this character-by-character...",
    "language": "pt-BR",
    "avatar_path": "/abs/path/to/avatar_circle.png" | null,
    "slides": [
      {
        "id": 1,
        "filename": "01_hook.png",
        "type": "hook",
        "layout": "text+image",
        "text": "Body text verbatim. Use \\n\\n between paragraphs.",
        "bottom": "Image description for text+image slides; empty for text-only."
      },
      ...
    ]
  }
"""

import argparse
import json
import sys
from pathlib import Path

import base64
import os

from openai import OpenAI


def load_openai_key() -> None:
    """Load OPENAI_API_KEY from env or common local key files, without printing it."""
    if os.environ.get("OPENAI_API_KEY"):
        return
    for candidate in (Path.home() / ".openai_key", Path.home() / ".config/openai/api_key"):
        if candidate.exists():
            key = candidate.read_text().strip()
            if key:
                os.environ["OPENAI_API_KEY"] = key
                return


def save_image(result, filename: str, out_dir: str) -> str:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    image_b64 = result.data[0].b64_json
    out_path = Path(out_dir) / filename
    out_path.write_bytes(base64.b64decode(image_b64))
    return str(out_path)


load_openai_key()
client = OpenAI()

TEMPLATE_PATH = str(Path(__file__).resolve().parents[1] / "assets" / "prompt_template.txt")


def build_bottom_block(
    bottom_image_description: str,
    has_subject_photo: bool = False,
) -> str:
    """Build the optional bottom-image instruction block.

    Two modes:
      - No subject photo: model generates a stand-in image from the description
      - With subject photo (real licensed photo of the protagonist): model
        composites the provided Image 2 into the bottom slot AS-IS

    Returns empty string for text-only slides (no bottom image).
    """
    if not bottom_image_description and not has_subject_photo:
        return (
            "\n\n"
            "ZONE 3 — INTENTIONALLY EMPTY (TEXT-ONLY SLIDE):\n"
            "- This slide has NO bottom image, NO photo, NO illustration, "
            "NO graphic, NO collage, NO inset card, NO screenshot. The area "
            "below the body text is solid dark-green background ONLY (the "
            "same color as the rest of the card).\n"
            "- DO NOT place the avatar (Image 1) anywhere except the header "
            "slot. DO NOT enlarge it, duplicate it, copy it into the body "
            "area, or use it as a bottom image. The avatar appears EXACTLY "
            "ONCE on this slide, in the header, at 64 px diameter.\n"
            "- DO NOT generate any new image, photograph, chart, or graphic "
            "in the bottom half of the canvas.\n"
            "- The card has exactly TWO content zones on this slide: header "
            "(top) and body text (middle). Below the body text is empty "
            "dark background until the bottom edge of the card.\n\n"
        )

    layout = (
        "\n\n"
        "ZONE 3 — BOTTOM IMAGE:\n"
        "- EXACTLY 56 px gap between the bottom of the body text and the top "
        "edge of this image. This gap MUST equal the header→body gap so the "
        "five vertical zones (top padding / header / body / image / bottom "
        "padding) feel evenly distributed.\n"
        "- Left edge aligns with the 64 px left padding (matches body text "
        "left edge).\n"
        "- Right edge respects the 64 px right padding.\n"
        "- Corners rounded at 12 px radius.\n"
        "- Bottom edge of the image sits 56 px above the card's bottom edge.\n"
        "- A single horizontal photo (NOT a collage), occupying the full "
        "available width inside the padding.\n\n"
    )

    if has_subject_photo:
        return layout + (
            "USE IMAGE 2 (the real licensed photograph provided as the second "
            "input) as the bottom image. Crop and fit it into the bottom slot "
            "with rounded corners — preserve the subject's face EXACTLY as in "
            "the input. DO NOT regenerate the face, DO NOT restyle, DO NOT "
            "adjust skin tone, age, or expression. The provided photo IS the "
            "bottom image; you are placing it, not redrawing it. If the "
            "photo's aspect ratio doesn't match the slot, crop tight on the "
            "subject's face/upper body — do not letterbox or distort. "
            "Keep the photo's original lighting and color grading.\n"
            f"\nContext (for cropping decisions): {bottom_image_description}\n"
        )

    return layout + (
        f"{bottom_image_description}\n\n"
        "Original artwork — do not reproduce a specific copyrighted "
        "photograph. No identifiable real-person likenesses other than what "
        "the user-provided avatar describes.\n"
    )


def make_prompt(manifest: dict, slide: dict) -> str:
    """Render the canonical template with this slide's variables filled in.

    When `subject_photo_path` is set on the slide, the prompt is prefixed with
    indexing instructions ("Image 1 = avatar, Image 2 = bottom photo") so the
    model places each input correctly.
    """
    template = Path(TEMPLATE_PATH).read_text()
    has_subject_photo = bool(slide.get("subject_photo_path"))
    base = template.format(
        display_name=manifest["display_name"],
        handle=manifest["handle"],
        handle_spelling_note=manifest.get("handle_spelling_note", ""),
        body_text=slide["text"],
        bottom_image_block=build_bottom_block(
            slide.get("bottom", ""),
            has_subject_photo=has_subject_photo,
        ),
    )
    if not has_subject_photo:
        return base
    # Prepend the multi-image indexing preamble
    preamble = (
        "TWO INPUT IMAGES are provided for this slide:\n"
        "  - Image 1: the circular avatar PNG with transparent corners — use "
        "this in the header avatar slot, AS-IS.\n"
        "  - Image 2: a real licensed photograph of the subject of the story "
        "— use this in the bottom-image slot (Zone 3), AS-IS.\n"
        "Do not swap them, do not blend them, do not redraw either face.\n\n"
    )
    return preamble + base


def generate_slide(
    manifest: dict, slide: dict, out_dir: str, quality: str = "medium"
) -> str:
    """Generate one slide.

    Image inputs (in order):
      1. avatar_path (manifest level) — required for first-person carousels
      2. subject_photo_path (slide level) — optional, for slides showing a
         real licensed photo of the subject (typically the HOOK slide)

    Falls back to images.generate() if no avatar_path AND no subject_photo_path.

    Quality defaults to "medium" — gpt-image-2 medium nails the X-card text
    cleanly at ~$0.07/slide vs. ~$0.19 for "high" (60%+ savings, ~$2 saved per
    12-slide carousel). Bump to "high" via --quality high for slides where
    text density is extreme or the subject photo needs to be pristine.
    """
    prompt = make_prompt(manifest, slide)
    avatar_path = manifest.get("avatar_path")
    subject_photo_path = slide.get("subject_photo_path")
    print(f"Generating {slide['filename']} (quality={quality})...", flush=True)

    image_inputs = []
    if avatar_path:
        image_inputs.append(open(avatar_path, "rb"))
    if subject_photo_path:
        image_inputs.append(open(subject_photo_path, "rb"))

    try:
        if image_inputs:
            result = client.images.edit(
                model="gpt-image-2",
                image=image_inputs,
                prompt=prompt,
                size="1024x1280",
                quality=quality,
            )
        else:
            result = client.images.generate(
                model="gpt-image-2",
                prompt=prompt,
                size="1024x1280",
                quality=quality,
            )
    finally:
        for f in image_inputs:
            f.close()

    path = save_image(result, slide["filename"], out_dir=out_dir)
    print(f"  Saved: {path}", flush=True)
    return path


def parse_only(value: str, total: int) -> list[int]:
    """Parse '1,2,3' or '5' into 0-based indices, validated against total."""
    if not value or value.lower() == "all":
        return list(range(total))
    indices = [int(x) - 1 for x in value.split(",") if x.strip()]
    bad = [i + 1 for i in indices if i < 0 or i >= total]
    if bad:
        raise ValueError(
            f"--only contains out-of-range indices: {bad} "
            f"(manifest has {total} slides)"
        )
    return indices



def load_identity_defaults(manifest: dict) -> dict:
    """Merge ~/.carroussel/identity.json into manifest when fields are omitted.

This keeps the public skill portable: every user renders their own display
name, handle and avatar instead of inheriting the original creator's identity.
    """
    path = Path.home() / ".carroussel" / "identity.json"
    if path.exists():
        identity = json.loads(path.read_text())
        for key in ("display_name", "handle", "handle_spelling_note", "language", "avatar_path"):
            if not manifest.get(key) and identity.get(key):
                manifest[key] = identity[key]
    return manifest

def validate_manifest(manifest: dict) -> None:
    """Catch obvious schema mistakes before burning API calls."""
    required = ["display_name", "handle", "slides"]
    missing = [k for k in required if k not in manifest]
    if missing:
        raise ValueError(f"Manifest missing required fields: {missing}")
    if not isinstance(manifest["slides"], list) or not manifest["slides"]:
        raise ValueError("Manifest 'slides' must be a non-empty list")
    for i, slide in enumerate(manifest["slides"]):
        for k in ["filename", "text"]:
            if k not in slide:
                raise ValueError(f"Slide {i + 1} missing required field: {k}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Instagram carousel slides from a manifest.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--manifest",
        required=True,
        help="Path to slides.json manifest (output of /humanizer step).",
    )
    parser.add_argument(
        "--out",
        required=True,
        help="Output directory for generated PNGs.",
    )
    parser.add_argument(
        "--only",
        type=str,
        default=None,
        help="Comma-separated 1-based slide indices, e.g. '1,2,3'. "
             "Default: generate every slide in the manifest.",
    )
    parser.add_argument(
        "--quality",
        choices=["low", "medium", "high"],
        default="medium",
        help="gpt-image-2 quality. medium (default) ~= $0.07/slide, high ~= "
             "$0.19/slide. Use 'high' selectively when text is unusually "
             "dense or the subject photo must be pristine.",
    )
    args = parser.parse_args()

    manifest_path = Path(args.manifest).expanduser()
    out_dir = str(Path(args.out).expanduser())

    manifest = load_identity_defaults(json.loads(manifest_path.read_text()))
    validate_manifest(manifest)

    indices = parse_only(args.only, len(manifest["slides"]))
    targets = [manifest["slides"][i] for i in indices]

    print(
        f"Manifest:    {manifest_path}",
        f"  topic:     {manifest.get('topic', '<unset>')}",
        f"  handle:    {manifest['handle']}",
        f"  avatar:    {manifest.get('avatar_path') or '<none — generate mode>'}",
        f"  slides:    {len(manifest['slides'])} total, generating {len(targets)}",
        f"  quality:   {args.quality}",
        f"Output dir:  {out_dir}",
        sep="\n",
        flush=True,
    )

    for slide in targets:
        generate_slide(manifest, slide, out_dir, quality=args.quality)

    print()
    print("Done.")
    print()
    print("AUDIT REMINDER: open every slide and verify:")
    print(f"  - Display name '{manifest['display_name']}' rendered correctly")
    print(f"  - Handle '{manifest['handle']}' rendered correctly (no auto-correct)")
    print("  - All BR-PT diacritics correct")
    print("  - Body text matches verbatim (no invented paragraphs)")
    if manifest.get("avatar_path"):
        print("  - Avatar visually identical across all slides")
    print(f"  open {out_dir}")


if __name__ == "__main__":
    main()
