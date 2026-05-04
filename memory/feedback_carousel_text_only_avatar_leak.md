---
name: Carousel Text-Only Slides — Forbid Avatar Reuse in Body Slot
description: When `client.images.edit(image=[avatar])` is called for a text-only slide, gpt-image-2 will often "spend" the input image by placing an enlarged copy of it as the bottom photo unless the prompt EXPLICITLY forbids any image below the body text
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
For `/carroussel` text-only slides (any slide where `bottom == ""` AND `subject_photo_path` is unset), the prompt must include an EXPLICIT "no image anywhere below the body" block. Empty silence about the bottom region is not enough — gpt-image-2 reuses the provided avatar input and inserts a giant copy of it where it thinks an image should go.

**Why:** the user flagged this on the Dario Amodei carousel slide 2 (2026-05-04). Slide 2 was marked `layout: "text-only"` and had `"bottom": ""` in the manifest. My `build_bottom_block` returned an empty string for that case. The prompt rendered with no bottom-zone instructions, the API call passed `image=[avatar]`, and the model decided to fill the bottom half with an enlarged version of the user's headshot. Result: a "context" slide with the user's face dominating the bottom — the audience thinks the user IS Dario Amodei.

**Root cause:** `images.edit()` interprets every input image as something to be "used." If you don't tell the model where each input goes AND what the empty zones contain, it improvises. Empty zones become canvases.

**How to apply (script fix):**

In `scripts/carousel.py`, `build_bottom_block()` must return an explicit "no-bottom-image" instruction when both flags are off, not an empty string:

```python
if not bottom_image_description and not has_subject_photo:
    return (
        "\n\n"
        "ZONE 3 — INTENTIONALLY EMPTY (TEXT-ONLY SLIDE):\n"
        "- This slide has NO bottom image, NO photo, NO illustration, "
        "NO graphic, NO collage, NO inset card. The area below the body "
        "text is solid dark-green background ONLY (the same color as the "
        "rest of the card).\n"
        "- DO NOT place the avatar (Image 1) anywhere except the header "
        "slot. DO NOT enlarge it, duplicate it, copy it into the body "
        "area, or use it as a bottom image. The avatar appears ONCE, in "
        "the header, at 64 px diameter.\n"
        "- DO NOT generate any new image, photograph, screenshot, chart, "
        "or graphic in the bottom half of the canvas.\n"
        "- The card has exactly TWO content zones: header (top) and body "
        "text (middle). Below the body text is empty dark background.\n\n"
    )
```

**How to apply (script-format check):**
- During the script-writing step, every text-only slide must have `"bottom": ""` exactly (empty string), and `"layout": "text-only"`.
- Validation: if `layout == "text-only"` but `bottom` has content, raise an error — the schema is inconsistent.

**Why this matters even more for first-person carousels:**
- The audience identifies the avatar as the post author (the user).
- If the avatar's face appears AGAIN as the "subject of the story" image, the audience conflates author with subject — they think the user is the person being discussed.
- This destroys the entire narrative frame ("the user is telling a story ABOUT someone else").

**Anti-pattern:** assuming the model will leave the bottom zone empty just because the prompt doesn't mention it. The opposite is true — undefined zones get improvised content. Always explicitly state what each zone contains, including "nothing."
