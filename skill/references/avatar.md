# Avatar Pipeline — Preprocessing + Consistency

The single biggest source of carousel quality issues during the Enzo Ferrari production was avatar drift. This doc captures the recipe that fixed it.

## The problem

When you call `client.images.generate()` (or `client.images.edit()` without a fixed avatar input) on each slide, gpt-image-2 reinterprets the avatar slightly each time. After 12 slides the face has visibly drifted — different beard density, slightly different hair, subtly different smile, occasionally a different shirt. Readers notice immediately when they swipe through the carousel.

Even worse: the model often defaults to "rounded square" instead of a perfect circle, even when you say "circle". The shape drifts too.

## The fix — preprocess once, pass as input every slide

1. **Pre-process the user's photo into a fixed circular PNG** with transparent corners. One file, generated once, reused across all slides.
2. **Use `client.images.edit(image=[that_file])`** instead of `client.images.generate()`. The avatar file is the input image.
3. **Tell the model to use it AS-IS:** "USE THE PROVIDED INPUT IMAGE EXACTLY AS-IS as the avatar. The input is already a perfectly circular cropped portrait with transparent corners. Place it directly into the avatar slot... DO NOT redesign, recrop, redraw, or reinterpret his face."

This works because `images.edit()` treats the input image as canonical content rather than a style reference. The model composites it into the new canvas instead of regenerating it.

## The Pillow recipe

Use `scripts/make_avatar.py`. Edit `SRC` and `OUT` paths inside, then run:

```bash
python ~/.claude/skills/carroussel/scripts/make_avatar.py
```

Core logic (already in the script):

```python
from PIL import Image, ImageDraw

img = Image.open(SRC).convert("RGBA")
W, H = img.size

# Square crop biased upward so the face is centered (not the chest)
side = min(W, H)
left = (W - side) // 2
top = max(0, int(H * 0.02))  # tweak this if face is too high/low
img_sq = img.crop((left, top, left+side, top+side)).resize((512, 512), Image.LANCZOS)

# Circular alpha mask
mask = Image.new("L", (512, 512), 0)
ImageDraw.Draw(mask).ellipse((0, 0, 512, 512), fill=255)

# Apply
out = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
out.paste(img_sq, (0, 0), mask)
out.save(OUT, "PNG")
```

**Tuning the crop:**
- The default `top = int(H * 0.02)` works for most portrait photos where the face is in the upper half.
- If the avatar shows too much chest, increase the value (e.g. `0.05`).
- If the top of the head is cut off, decrease (e.g. `0.0`).
- Always preview the output before generating slides — bad crop here = bad avatar everywhere.

## Calling images.edit with the avatar

```python
from openai_image_helpers import client, save_image

AVATAR = "~/.carroussel/avatar_circle.png"

with open(AVATAR, "rb") as f:
    result = client.images.edit(
        model="gpt-image-2",
        image=[f],
        prompt=prompt,  # see prompt template
        size="1024x1280",
        quality="high",
    )
save_image(result, "01_hook.png", out_dir=OUTPUT_DIR)
```

**Important:** open the file fresh for each slide (don't reuse a single file handle across the loop — once read, it's at EOF). Either re-open inside the loop or read into bytes once and pass the bytes.

## The avatar instruction block (paste into prompts)

This is the exact instruction language that worked across 12 slides:

```
- Avatar on the left: USE THE PROVIDED INPUT IMAGE EXACTLY AS-IS as the avatar. The input is already a perfectly circular cropped portrait with transparent corners. Place it directly into the avatar slot at approximately 96×96 px on the left side of the header. DO NOT redesign, recrop, redraw, or reinterpret his face — just place the provided circular image as the avatar. The avatar must be a perfect CIRCLE (matching the input shape — NOT a rounded square, NOT a square).
```

And in the constraints block:

```
- The avatar IS the provided input image (already a circular cropped portrait). Place it as-is — same face, same smile, same beard, same hair, same white shirt — DO NOT regenerate, redesign, or reinterpret it. Identical avatar across all slides.
```

The "same X, same Y, same Z" phrasing matters — it gives the model explicit per-feature anchors to preserve.

## When NOT to preprocess

- **Generic narrator carousels** (no real-person face) — describe the avatar in the prompt and use `images.generate()`. The drift across slides is acceptable for fictional/illustrative avatars.
- **Brand-mark avatars** (logo, icon, glyph) — generate the logo separately as a clean SVG/PNG, then preprocess the same way (square or circular crop, transparent corners, fixed input).

## Failure modes and fixes

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Face drifts between slides | Using `images.generate()` instead of `images.edit()` | Switch to edit endpoint with avatar input |
| Avatar is a rounded square not a circle | Prompt didn't emphasize "perfect CIRCLE — NOT rounded square" | Add the explicit shape callout |
| Avatar shape correct but face changed | Model still reinterpreting the input | Strengthen the AS-IS instruction; add per-feature preserve list |
| Edges of avatar look jagged | Pillow mask was hard-edged at low res | Increase preprocessing resolution to 1024×1024 (oversample) — but 512 usually suffices |
| Avatar is the right shape but wrong content (different person) | File handle exhausted, model fell back to generation | Re-open file per slide or pass bytes |
| Avatar position drifts (left → center → cut off) | Prompt didn't pin position | Add "left side of the header, vertically centered against the name+handle stack" |

## Two-input compositions (advanced)

If you need both a fixed avatar AND a fixed bottom photo (e.g. a real product shot), pass both as inputs:

```python
result = client.images.edit(
    model="gpt-image-2",
    image=[avatar_file, bottom_photo_file],
    prompt=prompt_with_image1_image2_indexing,
    ...
)
```

Then in the prompt, index them: "Image 1 is the avatar — place as circular avatar in header. Image 2 is the bottom photo — place in the bottom third with rounded corners." Without indexing, the model often blends them or picks the wrong one for each slot.
