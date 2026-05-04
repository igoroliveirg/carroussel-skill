---
name: Carousel Typography & Header Sizing — Lock Across Slides
description: Body font size, avatar size, display name size, and handle size must be EXACTLY constant across every slide of an X-style Instagram carousel — not interpreted per-slide by the model
type: feedback
originSessionId: 4a348a9f-0b78-445d-aede-e29d3645efb7
---
On every X-style Instagram carousel (`/carroussel`), four design elements must be **pixel-identical across all slides** in the deck:

1. **Avatar circle diameter** (header)
2. **Display name font size** (header)
3. **Handle font size** (header)
4. **Body text font size** (slide body)

**Why:** the user flagged this on the Dario Amodei carousel (2026-05-04). When generating slides one at a time, gpt-image-2 reinterprets sizing each call — slide 1 might have a 90px avatar with 38px display name, slide 2 ends up with a 110px avatar and 32px display name. The variance is small per slide but obvious when the carousel is swiped through. It breaks the "this is one continuous post" illusion that makes the X-screenshot template work.

**How to apply:**
- The `assets/prompt_template.txt` in the carroussel skill must specify exact pixel sizes (not ranges, not "approximately") for all four elements.
- Locked values (1024×1280 canvas) — header is 25% smaller than the original spec; the bigger header dominated the slide and made it feel like a banner instead of an X post:
  - Avatar: **72 px diameter** (perfect circle)
  - Display name: **28 px**, bold sans-serif
  - Verified check badge: **16 px** circle, immediately to the right of name
  - Handle: **21 px**, regular weight, muted gray (#71767B)
  - Body text: **48 px**, regular weight, line-height ~64 px (body stays large — that's the post's center of attention)
- Add an explicit constraint line: "These sizes MUST be IDENTICAL across all slides in this carousel — do not vary, do not scale to fit, do not reinterpret per slide."
- The constraint block at the prompt's end should restate the lock: "Header dimensions and body font size are FIXED across all slides — same pixel values every time."
- When auditing slides post-generation, eyeball the header heights and body font sizes against each other. Stack two slides side by side — anything that looks visibly different in scale needs `--only N` retry.
- For slides with unusually short body text (e.g. lesson, hook), do NOT let the model auto-enlarge the font to fill the canvas. Keep body font at the locked size and leave generous empty space below.
